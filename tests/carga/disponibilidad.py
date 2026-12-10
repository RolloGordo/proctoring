"""Disponibilidad: MTTR medido provocando caídas, y MTBF observado en producción.

    uv run python disponibilidad.py --salida ../../docs/evidence/AVAILABILITY

**MTTR (tiempo medio de recuperación)** en el entorno aislado. Mientras una sonda
pide `/health` y `GET /me/exams` por el balanceador cada 100 ms, se provoca una
caída real (se mata el proceso desde el host con SIGKILL, como un fallo de
memoria; no `docker stop`, que Docker no reinicia) y se mide:

- **una réplica de la API** de dos: ¿lo nota el estudiante? (el balanceador
  reintenta en la otra) y cuánto tarda la réplica en volver;
- **todas las réplicas**: caída total, cuánto dura el corte que ve el cliente;
- **Redis**: la API sigue (el límite de peticiones cae a memoria) y vuelve sola.

Cada escenario se repite `--repeticiones` veces; el MTTR es la media.

**MTBF (tiempo medio entre fallos)** de producción, solo lectura: el historial de
tareas de Docker Swarm de cada servicio (cuándo arrancó cada una y si terminó por
un fallo o por un despliegue). Swarm guarda pocas tareas por servicio, así que es
una **cota inferior** sobre la ventana observada, y así se dice en el informe.

Salida: `metrics.json`, `report.md`, `probe-<escenario>-<i>.csv`.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import subprocess
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

AQUI = Path(__file__).resolve().parent
LB = "http://localhost:8080"


def sh(*args: str) -> str:
    return subprocess.run(list(args), capture_output=True, text=True, check=True).stdout.strip()


def contenedores(prefijo: str) -> list[str]:
    return [n for n in sh("docker", "ps", "--format", "{{.Names}}").splitlines() if n.startswith(prefijo)]


def matar(nombre: str) -> None:
    """SIGKILL al proceso principal desde el host: para Docker es una caída, no una parada."""
    pid = sh("docker", "inspect", "-f", "{{.State.Pid}}", nombre)
    subprocess.run(["sudo", "-n", "kill", "-9", pid], check=True)


def sano(nombre: str) -> bool:
    try:
        estado = sh("docker", "inspect", "-f", "{{.State.Running}} {{.RestartCount}}", nombre)
    except subprocess.CalledProcessError:
        return False
    return estado.startswith("true")


class Sonda(threading.Thread):
    """Lo que ve un cliente: una petición cada 100 ms por el balanceador."""

    def __init__(self, token: str) -> None:
        super().__init__(daemon=True)
        self.token, self.filas, self.parar = token, [], threading.Event()

    def run(self) -> None:
        t0 = time.time()
        with httpx.Client(base_url=LB, timeout=2) as c:
            while not self.parar.is_set():
                inicio = time.time()
                try:
                    r = c.get("/api/v1/me/exams", headers={"Authorization": f"Bearer {self.token}"})
                    ok, codigo = r.status_code == 200, r.status_code
                except httpx.HTTPError as e:
                    ok, codigo = False, type(e).__name__
                self.filas.append({"t": round(inicio - t0, 2), "ok": ok, "codigo": codigo, "ms": round((time.time() - inicio) * 1000)})
                time.sleep(max(0, 0.1 - (time.time() - inicio)))

    def corte(self, desde: float) -> dict[str, Any]:
        """Del instante de la caída en adelante: cuántas fallaron y cuánto duró el corte."""
        despues = [f for f in self.filas if f["t"] >= desde]
        fallos = [f for f in despues if not f["ok"]]
        if not fallos:
            return {"peticiones": len(despues), "fallidas": 0, "corte_visible_s": 0.0}
        return {"peticiones": len(despues), "fallidas": len(fallos), "corte_visible_s": round(fallos[-1]["t"] - fallos[0]["t"] + 0.1, 2), "codigos": sorted({str(f["codigo"]) for f in fallos})}


def escenario(nombre: str, victimas: list[str], token: str, salida: Path, i: int) -> dict[str, Any]:
    sonda = Sonda(token)
    sonda.start()
    time.sleep(3)
    reinicios_antes = {v: int(sh("docker", "inspect", "-f", "{{.RestartCount}}", v)) for v in victimas}
    t_caida = time.time()
    desde = sonda.filas[-1]["t"] if sonda.filas else 0.0
    for v in victimas:
        matar(v)
    # Recuperado = cada víctima corre otra vez con un reinicio más y la API responde.
    recuperado = None
    while time.time() - t_caida < 180:
        volvieron = all(sano(v) and int(sh("docker", "inspect", "-f", "{{.RestartCount}}", v)) > reinicios_antes[v] for v in victimas)
        if volvieron and sonda.filas and sonda.filas[-1]["ok"]:
            recuperado = time.time() - t_caida
            break
        time.sleep(0.2)
    time.sleep(5)
    sonda.parar.set()
    sonda.join()
    with (salida / f"probe-{nombre}-{i}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["t", "ok", "codigo", "ms"])
        w.writeheader()
        w.writerows(sonda.filas)
    return {"escenario": nombre, "repeticion": i, "victimas": victimas, "recuperacion_s": round(recuperado, 2) if recuperado else None, **sonda.corte(desde)}


def mtbf_produccion() -> dict[str, Any]:
    """Historial de tareas de Swarm de cada servicio de producción (solo lectura)."""
    servicios = [s for s in sh("docker", "service", "ls", "--format", "{{.Name}}").splitlines() if s.split("-")[0] in ("api", "web", "ai", "redis")]
    salida: dict[str, Any] = {}
    for s in servicios:
        tareas = [json.loads(x) for x in sh("docker", "service", "ps", s, "--no-trunc", "--format", "{{json .}}").splitlines()]
        fallos = [t for t in tareas if t.get("Error") and "shutdown" not in t["CurrentState"].lower()]
        corriendo = [t for t in tareas if t["CurrentState"].startswith("Running")]
        creado = sh("docker", "service", "inspect", s, "-f", "{{.CreatedAt}}")
        inicio = datetime.fromisoformat(creado.split(".")[0].replace(" ", "T")).replace(tzinfo=UTC)
        horas = (datetime.now(UTC) - inicio).total_seconds() / 3600
        salida[s] = {
            "observado_desde": inicio.isoformat(), "horas_observadas": round(horas, 1), "tareas_en_historial": len(tareas),
            "corriendo": len(corriendo), "fallos": [{"estado": t["CurrentState"], "error": t["Error"][:160]} for t in fallos],
            "mtbf_h": round(horas / len(fallos), 1) if fallos else None,
            "mtbf_cota_inferior_h": round(horas, 1) if not fallos else None,
        }
    return salida


def informe(d: dict[str, Any]) -> str:
    t = ["# Disponibilidad: MTTR y MTBF", "", f"Corrida del {d['fecha'][:10]}.", "", "## MTTR (entorno aislado, caídas provocadas)", "",
         "| Escenario | Repeticiones | MTTR medio (s) | Peor (s) | Peticiones fallidas que vio el cliente (media) | Corte visible medio (s) |", "|---|---:|---:|---:|---:|---:|"]
    for nombre, r in d["mttr"].items():
        t.append(f"| {nombre} | {r['n']} | {r['mttr_s']} | {r['peor_s']} | {r['fallidas_media']} | {r['corte_visible_media_s']} |")
    t += ["", "La recuperación cuenta desde la caída hasta que el contenedor corre otra vez (Docker lo reinicia) y la API responde por el balanceador. "
          "El corte visible es lo que notó un cliente que pide cada 100 ms.", "", "## MTBF (producción, historial de Swarm)", "",
          "| Servicio | Horas observadas | Tareas en historial | Fallos | MTBF (h) |", "|---|---:|---:|---:|---:|"]
    for s, r in d["mtbf"].items():
        mtbf = r["mtbf_h"] if r["mtbf_h"] is not None else f"> {r['mtbf_cota_inferior_h']} (sin fallos)"
        t.append(f"| {s} | {r['horas_observadas']} | {r['tareas_en_historial']} | {len(r['fallos'])} | {mtbf} |")
    disp = d.get("disponibilidad_estimada")
    if disp:
        t += ["", f"Disponibilidad estimada de la API = MTBF / (MTBF + MTTR) = **{disp}** (con el MTBF como cota inferior, es también una cota inferior)."]
    t += ["", "Swarm guarda pocas tareas por servicio: el MTBF es una cota inferior sobre la ventana observada, no una media de muchos fallos.", "",
          "_Generado por `tests/carga/disponibilidad.py` a partir de `metrics.json`._", ""]
    return "\n".join(t)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--salida", required=True, type=Path)
    p.add_argument("--repeticiones", type=int, default=3)
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)

    import sys

    sys.path.insert(0, str(AQUI.parent))
    from comun import persona

    token = persona(nombre="Sonda Disponibilidad").token
    api = sorted(contenedores("carga-api-"))
    assert len(api) >= 2, "hacen falta al menos dos réplicas (docker compose ... --scale api=2)"
    redis = contenedores("carga-redis")
    corridas: list[dict[str, Any]] = []
    for i in range(1, a.repeticiones + 1):
        for nombre, victimas in (("una-replica-de-la-api", api[:1]), ("todas-las-replicas", api), ("redis", redis)):
            r = escenario(nombre, victimas, token, a.salida, i)
            print(json.dumps(r, ensure_ascii=False), flush=True)
            corridas.append(r)
            time.sleep(10)

    mttr: dict[str, Any] = {}
    for nombre in dict.fromkeys(c["escenario"] for c in corridas):
        rs = [c for c in corridas if c["escenario"] == nombre]
        rec = [c["recuperacion_s"] for c in rs if c["recuperacion_s"] is not None]
        mttr[nombre] = {"n": len(rs), "mttr_s": round(statistics.fmean(rec), 2) if rec else None, "peor_s": max(rec, default=None),
                        "sin_recuperar": len(rs) - len(rec), "fallidas_media": round(statistics.fmean(c["fallidas"] for c in rs), 1),
                        "corte_visible_media_s": round(statistics.fmean(c["corte_visible_s"] for c in rs), 2)}
    mtbf = mtbf_produccion()
    datos: dict[str, Any] = {"fecha": datetime.now(UTC).isoformat(), "corridas": corridas, "mttr": mttr, "mtbf": mtbf}
    api_prod = next((v for k, v in mtbf.items() if k.startswith("api")), None)
    mttr_api = mttr.get("todas-las-replicas", {}).get("mttr_s")
    if api_prod and mttr_api:
        horas = api_prod["mtbf_h"] or api_prod["mtbf_cota_inferior_h"]
        datos["disponibilidad_estimada"] = f"{100 * horas * 3600 / (horas * 3600 + mttr_api):.4f} %"
    (a.salida / "metrics.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    (a.salida / "report.md").write_text(informe(datos), encoding="utf-8")
    return 0 if all(v["sin_recuperar"] == 0 for v in mttr.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
