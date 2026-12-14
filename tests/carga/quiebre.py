"""Punto de quiebre con escalamiento horizontal (pedido del docente, 13/12).

    uv run python quiebre.py --salida <carpeta> --pasos 250,500,1000,1500,2000,3000

«Ustedes le colocan un estrés… diez, cien, mil, diez mil: ¿en qué momento se cae esa máquina? Si han
hecho escalamiento horizontal, ¿en qué momento se carga el otro docker?».

Sube la carga por escalones de estudiantes **simultáneos** rindiendo el examen completo por HTTP
(Locust, perfil «examen»: ingreso con código, sala, preguntas, respuestas, señales y entrega) hasta que
el sistema se cae, y mientras tanto corre el **autoescalador** de producción (`deploy/autoescalado/`)
sobre las réplicas de la API del entorno aislado: arranca con 2 y puede llegar a 5. Cada decisión del
autoescalador queda en `autoescalado.csv`, con la hora, la CPU media y cuántas réplicas había.

Un escalón **cae** si los errores pasan del 5 % o el p95 de todas las peticiones pasa de 15 s: a partir
de ahí un examen real ya no se puede rendir. Al primer escalón caído se para (no tiene sentido seguir
cargando una máquina caída) y se anota cuál fue.

**Qué cubre:** solo la API por HTTP (sin cámara, voz ni transcripción, que se miden en
`escalones.py`): es la pregunta de cuántos estudiantes caben antes de que caiga, no la de la IA.

Escribe en `--salida`: `metrics.json`, `report.md`, `paso-<N>.html` y sus CSV de Locust,
`paso-<N>-recursos.csv` (CPU y memoria por contenedor) y `autoescalado.csv`.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
COMPOSE = ["docker", "compose", "-f", str(AQUI / "docker-compose.carga.yml"), "-p", "carga"]
ERRORES_CAIDA = 0.05
P95_CAIDA_MS = 15_000
POR_EXAMEN = 60


def sh(*args: str) -> None:
    subprocess.run(list(args), check=True, cwd=AQUI)


def agregado(base: Path) -> dict[str, float]:
    with open(f"{base}_stats.csv", encoding="utf-8") as f:
        fila = next(r for r in csv.DictReader(f) if r["Name"] == "Aggregated")
    total = int(fila["Request Count"])
    fallos = int(fila["Failure Count"])
    return {
        "peticiones": total, "fallos": fallos, "tasa_error": fallos / total if total else 1.0,
        "mediana_ms": float(fila["Median Response Time"]), "p95_ms": float(fila["95%"]),
        "p99_ms": float(fila["99%"]), "rps": float(fila["Requests/s"]),
    }


def es_subida(decision: str) -> bool:
    """El autoescalador escribe «igual» o «a->b»; sube si b > a."""
    if "->" not in decision:
        return False
    a, b = decision.split("->")
    return int(b) > int(a)


def replicas_vistas(registro: Path, desde: float, hasta: float) -> dict[str, float]:
    """Mínimo y máximo de réplicas, y CPU media más alta, que vio el autoescalador en el escalón."""
    if not registro.exists():
        return {}
    filas = []
    with registro.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = datetime.fromisoformat(r["hora"]).timestamp()
            if desde <= t <= hasta:
                filas.append(r)
    if not filas:
        return {}
    return {
        "replicas_min": min(int(r["replicas"]) for r in filas),
        "replicas_max": max(int(r["replicas"]) for r in filas),
        "cpu_media_max": max(float(r["cpu_media"]) for r in filas),
        "subidas": sum(1 for r in filas if es_subida(r["decision"])),
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--pasos", default="250,500,1000,1500,2000,3000")
    p.add_argument("--duracion-examen", type=int, default=180, help="segundos rindiendo en cada escalón")
    p.add_argument("--ingreso-por-segundo", type=int, default=50)
    # Un solo proceso: con --processes cada proceso de Locust asigna estudiantes desde el inicio de la misma
    # lista y varios usuarios virtuales terminan siendo el mismo estudiante (corrida-01, inválida por eso).
    a = p.parse_args()
    salida = a.salida.resolve()
    salida.mkdir(parents=True, exist_ok=True)
    pasos = [int(x) for x in a.pasos.split(",")]

    # Arranca con el mínimo del autoescalador: es él quien decide cuándo hace falta otra réplica.
    sh(*COMPOSE, "up", "-d", "--scale", "api=2", "--no-recreate")
    registro = salida / "autoescalado.csv"
    autoescalador = subprocess.Popen(
        [sys.executable, str(RAIZ / "deploy" / "autoescalado" / "autoescalador.py"), "--patron", "carga-api",
         "--comando", " ".join(COMPOSE) + " up -d --scale api={n} --no-recreate",
         "--min", "2", "--max", "5", "--intervalo", "15", "--registro", str(registro)],
        cwd=AQUI, stdout=(salida / "autoescalador.log").open("w"), stderr=subprocess.STDOUT,
    )
    resultados, cae_en = [], None
    try:
        for n in pasos:
            examenes = max(1, round(n / POR_EXAMEN))
            sh("uv", "run", "python", "preparar.py", "datos", "--examenes", str(examenes), "--por-examen",
               str(POR_EXAMEN), "--docentes", str(examenes))
            usuarios = examenes * POR_EXAMEN + examenes
            segundos = usuarios // a.ingreso_por_segundo + 40 + a.duracion_examen + 90
            base = salida / f"paso-{usuarios}"
            entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "EXAMEN_SEGUNDOS": str(a.duracion_examen),
                       "MARGEN_ENTREGA_SEGUNDOS": "60", "PERFIL": "examen"}
            muestreo = subprocess.Popen([sys.executable, "recursos.py", f"{base}-recursos.csv"], cwd=AQUI, env=entorno)
            inicio = time.time()
            try:
                subprocess.run(
                    ["uv", "run", "locust", "-f", "locustfile.py", "--headless", "-H", "http://localhost:8080",
                     "-u", str(usuarios), "-r", str(a.ingreso_por_segundo), "-t", f"{segundos}s", "--only-summary",
                     "--csv", str(base), "--html", f"{base}.html"],
                    cwd=AQUI, env=entorno, check=False, timeout=segundos + 300,
                )
            except subprocess.TimeoutExpired:
                pass
            finally:
                muestreo.terminate()
                try:
                    muestreo.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    muestreo.kill()
            fin = time.time()
            try:
                datos = agregado(base)
            except (FileNotFoundError, StopIteration):
                datos = {"peticiones": 0, "fallos": 0, "tasa_error": 1.0, "mediana_ms": 0, "p95_ms": 0, "p99_ms": 0, "rps": 0}
            datos.update(replicas_vistas(registro, inicio, fin))
            cae = datos["tasa_error"] > ERRORES_CAIDA or datos["p95_ms"] > P95_CAIDA_MS
            resultados.append({"estudiantes": usuarios - examenes, "usuarios": usuarios, "segundos": round(fin - inicio),
                               "cae": cae, **datos})
            print(f"[quiebre] {usuarios - examenes} estudiantes: {datos}", flush=True)
            if cae:
                cae_en = usuarios - examenes
                break
            time.sleep(60)  # que el sistema se asiente antes del siguiente escalón
    finally:
        autoescalador.terminate()
        try:
            autoescalador.wait(timeout=15)
        except subprocess.TimeoutExpired:
            autoescalador.kill()

    metricas = {"fecha": datetime.now(UTC).isoformat(timespec="seconds"), "criterio_caida": {
        "errores": ERRORES_CAIDA, "p95_ms": P95_CAIDA_MS}, "pasos": resultados, "cae_en": cae_en}
    (salida / "metrics.json").write_text(json.dumps(metricas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    escribir_informe(salida, metricas)
    return 0


def escribir_informe(salida: Path, m: dict) -> None:
    filas = ["| Estudiantes | Peticiones | Errores | Mediana | p95 | p99 | Peticiones/s | Réplicas (mín→máx) | CPU media máx | ¿Cae? |",
             "|---:|---:|---:|---:|---:|---:|---:|---|---:|---|"]
    for r in m["pasos"]:
        filas.append(f"| {r['estudiantes']} | {r['peticiones']} | {100 * r['tasa_error']:.2f} % | {r['mediana_ms']:.0f} ms | "
                     f"{r['p95_ms']:.0f} ms | {r['p99_ms']:.0f} ms | {r['rps']:.1f} | "
                     f"{r.get('replicas_min', '—')} → {r.get('replicas_max', '—')} | {r.get('cpu_media_max', '—')} % | "
                     f"{'**sí**' if r['cae'] else 'no'} |")
    primera_subida = None
    registro = salida / "autoescalado.csv"
    if registro.exists():
        with registro.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if es_subida(r["decision"]):
                    primera_subida = r
                    break
    texto = [
        "# Punto de quiebre con escalamiento horizontal", "",
        "Solo la API por HTTP: examen completo con Locust, sin cámara ni voz. El autoescalador de producción "
        "corre sobre las réplicas de la API del entorno aislado (mínimo 2, máximo 5; sube si la CPU media pasa "
        "del 70 % durante 45 s).", "",
        f"Un escalón cae si los errores pasan del {100 * m['criterio_caida']['errores']:.0f} % o el p95 pasa de "
        f"{m['criterio_caida']['p95_ms'] / 1000:.0f} s.", "",
        *filas, "",
        f"**Se cae con {m['cae_en']} estudiantes simultáneos.**" if m["cae_en"] else
        "**No se cayó en ningún escalón probado.**", "",
        (f"El autoescalador agregó la primera réplica a las {primera_subida['hora']} UTC ({primera_subida['decision']} "
         f"réplicas, CPU media {primera_subida['cpu_media']} %). Cada decisión está en `autoescalado.csv`.")
        if primera_subida else "El autoescalador no necesitó agregar réplicas.", "",
    ]
    (salida / "report.md").write_text("\n".join(texto), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
