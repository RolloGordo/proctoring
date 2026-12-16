"""Eficacia de la app de escritorio: foco de ventana y procesos sospechosos.

Arranca Electron con `escritorio/arnes.cjs`, que carga el proceso principal compilado de la
app (`apps/desktop/out/main/index.js`, el del instalador) y provoca situaciones controladas.
Lo detectado se lee del registro de la propia app. Ver el arnés para el detalle de cada ensayo.

Necesita la app compilada (`npm run build` en `apps/desktop`) y Windows (los procesos se
simulan con copias renombradas de PING.EXE).

Uso: python escritorio.py --salida <carpeta>
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
ELECTRON = RAIZ / "apps/desktop/node_modules/.bin" / ("electron.cmd" if sys.platform == "win32" else "electron")


def tabla(sub: list[dict]) -> dict:
    vp = sum(1 for x in sub if x["positivo"] and x["detectado"])
    fn = sum(1 for x in sub if x["positivo"] and not x["detectado"])
    fp = sum(1 for x in sub if not x["positivo"] and x["detectado"])
    vn = sum(1 for x in sub if not x["positivo"] and not x["detectado"])
    n = vp + fn + fp + vn
    return {"n": n, "vp": vp, "fn": fn, "fp": fp, "vn": vn, "accuracy": round((vp + vn) / n, 4) if n else None,
            "fpr": round(fp / (fp + vn), 4) if fp + vn else None,
            "sensibilidad": round(vp / (vp + fn), 4) if vp + fn else None}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, required=True)
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    if not (RAIZ / "apps/desktop/out/main/index.js").exists():
        print("Falta compilar la app: npm run build en apps/desktop", file=sys.stderr)
        return 2
    env = {**os.environ, "EFICACIA_SALIDA": str(a.salida.resolve()), "PROCTORING_PANEL": "1"}
    with (a.salida / "app.log").open("w", encoding="utf-8") as log:
        r = subprocess.run([str(ELECTRON), str(AQUI / "escritorio/arnes.cjs")], env=env, stdout=log,
                           stderr=subprocess.STDOUT, timeout=1800, check=False)
    if r.returncode != 0 or not (a.salida / "ensayos.json").exists():
        print(f"El arnés terminó con {r.returncode}; ver app.log", file=sys.stderr)
        return 1
    datos = json.loads((a.salida / "ensayos.json").read_text(encoding="utf-8"))
    ensayos = datos["ensayos"]
    foco_todos = [e for e in ensayos if e["modulo"] == "foco"]
    foco = [e for e in foco_todos if e.get("evaluable", True)]
    # Un programa que ya estaba abierto en el equipo antes de empezar no puede «aparecer» de nuevo:
    # el monitor avisa una sola vez por proceso. Esos ensayos no se pueden evaluar aquí.
    ya_abiertos = {str(e.get("detalle")) for e in datos["eventos_antes_de_empezar"] if e["tipo"] == "suspicious_process"}
    procesos, no_evaluables = [], []
    for e in ensayos:
        if e["modulo"] != "procesos":
            continue
        nombre = e["caso"].lower().removesuffix(".exe")
        (no_evaluables if nombre in ya_abiertos else procesos).append(e)
    # Error de la duración medida frente a la real, en los positivos detectados.
    errores = [abs(e["duracion_medida_ms"][0] - e["duracion_real_ms"]) for e in foco if e["positivo"] and e["duracion_medida_ms"]]
    m = {
        "electron": datos["electron"], "plataforma": datos["plataforma"],
        "foco": {**tabla(foco),
                 "por_duracion": {d: tabla([e for e in foco if e["positivo"] and e["duracion_real_ms"] == d])["sensibilidad"]
                                  for d in sorted({e["duracion_real_ms"] for e in foco if e["positivo"]})},
                 "eventos_duplicados": sum(1 for e in foco if e["eventos"] > 1),
                 "no_evaluables_sin_foco_de_partida": len(foco_todos) - len(foco),
                 "error_duracion_ms": {"max": max(errores), "medio": round(sum(errores) / len(errores), 1)} if errores else None},
        "procesos": {**tabla(procesos),
                     "no_detectados": [e["caso"] for e in procesos if e["positivo"] and not e["detectado"]],
                     "falsas_alarmas": [e["caso"] for e in procesos if not e["positivo"] and e["detectado"]],
                     "no_evaluables_ya_abiertos_en_el_equipo": [e["caso"] for e in no_evaluables]},
        "monitores": "no medido: no se puede conectar un monitor de verdad desde una prueba automática",
    }
    (a.salida / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
