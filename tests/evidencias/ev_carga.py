"""Evidencias de las pruebas de carga con Locust y su interfaz web (en el VPS).

    cd tests/carga && uv run --with playwright --with ansi2html --with pygments --with matplotlib \
        python ../evidencias/ev_carga.py <salida>

Por cada corrida: siembra los exámenes, lanza Locust con la interfaz web
(`--autostart`), toma capturas reales de sus pestañas durante y al final, mide
CPU y memoria de cada contenedor y guarda las estadísticas en CSV.
"""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from captura import cerrar, codigo, navegador, terminal  # noqa: E402

LT = AQUI.parents[1] / "tests" / "carga"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
CORRIDAS = json.loads(os.environ["CORRIDAS"]) if os.environ.get("CORRIDAS") else [
    {"nombre": "examen-60", "examenes": 1, "estudiantes": 60, "ingreso": 10, "replicas": 2},
    {"nombre": "simultaneo-300", "examenes": 5, "estudiantes": 300, "ingreso": 10, "replicas": 2},
]
EXAMEN_S, MARGEN_S = 240, 60


def capturar_ui(p: Any, nombre: str) -> list[str]:
    rutas = []
    for pestaña in ("Statistics", "Charts", "Failures"):
        try:
            p.get_by_role("tab", name=pestaña).click(timeout=5000)
        except Exception:  # noqa: BLE001
            try:
                p.get_by_text(pestaña, exact=True).first.click(timeout=5000)
            except Exception:  # noqa: BLE001
                continue
        p.wait_for_timeout(2500)
        ruta = OUT / f"{nombre}-{pestaña.lower()}.png"
        p.screenshot(path=str(ruta), full_page=True)
        rutas.append(ruta.name)
    return rutas


resultados: list[dict[str, Any]] = []
for c in CORRIDAS:
    subprocess.run(["docker", "compose", "-f", "docker-compose.carga.yml", "-p", "carga", "up", "-d", "--scale", f"api={c.get('replicas', 2)}"], cwd=LT, check=True, capture_output=True)
    time.sleep(15)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "EXAMEN_SEGUNDOS": str(EXAMEN_S), "MARGEN_ENTREGA_SEGUNDOS": str(MARGEN_S), "PERFIL": "examen", "SUPABASE_CLI": "supabase"}
    subprocess.run(["uv", "run", "python", "preparar.py", "datos", "--examenes", str(c["examenes"]), "--por-examen", "60", "--docentes", str(c["examenes"])], cwd=LT, env=env, capture_output=True, text=True, check=True)
    usuarios = c["estudiantes"] + c["examenes"]
    segundos = usuarios // c["ingreso"] + 40 + EXAMEN_S + MARGEN_S + 30
    rec_csv = OUT / f"{c['nombre']}-recursos.csv"
    muestreo = subprocess.Popen([sys.executable, "recursos.py", str(rec_csv)], cwd=LT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cmd = ["uv", "run", "locust", "-f", "locustfile.py", "-H", "http://localhost:8080", "-u", str(usuarios), "-r", str(c["ingreso"]), "-t", f"{segundos}s",
           "--autostart", "--autoquit", "90", "--web-host", "127.0.0.1", "--web-port", "8089", "--csv", str(OUT / c["nombre"]), "--html", str(OUT / f"{c['nombre']}.html")]
    loc = subprocess.Popen(cmd, cwd=LT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(12)
    p = navegador().new_page(viewport={"width": 1500, "height": 950})
    p.goto("http://127.0.0.1:8089/")
    time.sleep(max(30, segundos * 0.55))
    medio = capturar_ui(p, f"{c['nombre']}-durante")
    # Esperar el final: Locust deja la interfaz 90 s más gracias a --autoquit.
    fin = time.time() + segundos
    while time.time() < fin and "STOPPED" not in p.locator("body").inner_text().upper():
        time.sleep(5)
    p.reload()
    p.wait_for_timeout(3000)
    final = capturar_ui(p, f"{c['nombre']}-final")
    p.close()
    salida = loc.communicate(timeout=400)[0]
    muestreo.terminate()
    muestreo.wait(timeout=20)
    (OUT / f"{c['nombre']}-salida.txt").write_text(salida, encoding="utf-8")
    resumen_rec = subprocess.run([sys.executable, "recursos.py", "resumir", str(rec_csv)], cwd=LT, env=env, capture_output=True, text=True).stdout
    terminal(resumen_rec, f"python recursos.py resumir {rec_csv.name}", OUT / f"{c['nombre']}-recursos.png", "CPU y memoria por contenedor durante la corrida")
    cola = "\n".join(l for l in salida.splitlines() if l.strip())[-6000:]
    terminal(cola, " ".join(cmd[2:8]) + " …", OUT / f"{c['nombre']}-consola.png", "salida de Locust al terminar", max_lineas=70)
    filas = list(csv.DictReader((OUT / f"{c['nombre']}_stats.csv").open(encoding="utf-8")))
    resultados.append({**c, "capturas_durante": medio, "capturas_final": final, "stats": filas, "recursos": resumen_rec, "duracion_s": segundos})

texto = (LT / "locustfile.py").read_text(encoding="utf-8").splitlines()
i = next(n for n, l in enumerate(texto) if l.startswith("class Estudiante"))
codigo(LT / "locustfile.py", i + 1, min(i + 45, len(texto)), OUT / "codigo-estudiante.png", LT.parent)
j = next(n for n, l in enumerate(texto) if l.startswith("class Docente"))
codigo(LT / "locustfile.py", j + 1, min(j + 40, len(texto)), OUT / "codigo-docente.png", LT.parent)
cerrar()
(OUT / "resultados.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo", OUT)
