"""Métricas de calidad del código de la API: cobertura del dominio, complejidad y mutación.

    python tests/calidad/metricas_codigo.py --salida <carpeta> [--mutmut pruebas-out/mutmut.json]

- **Cobertura del dominio** (ramas incluidas) con toda la suite de la API: pytest-cov.
- **Complejidad ciclomática** de todo `services/api/src` (McCabe, 1976): radon.
- **Mutación** del dominio: mutmut es lento (horas), así que se lee la corrida guardada si se pasa.

Deja los archivos de las herramientas y `report.md` en la carpeta de la corrida; ninguna cifra se
escribe a mano. Lo corre `python tests/evidencia.py CODE-QUALITY`.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
API = RAIZ / "services" / "api"
RANGOS = [(5, "A"), (10, "B"), (20, "C"), (30, "D"), (40, "E")]


def correr(comando: str, archivo: Path) -> int:
    with archivo.open("w", encoding="utf-8") as f:
        return subprocess.run(comando, cwd=API, shell=True, stdout=f, stderr=subprocess.STDOUT).returncode


def rango(cc: float) -> str:
    return next((r for tope, r in RANGOS if cc <= tope), "F")


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--salida", required=True)
    a.add_argument("--mutmut", default=str(RAIZ / "pruebas-out" / "mutmut.json"))
    args = a.parse_args()
    SALIDA = Path(args.salida).resolve()
    SALIDA.mkdir(parents=True, exist_ok=True)
    cov = SALIDA / "coverage-domain.json"
    c1 = correr(f'uv run -q --with pytest-cov pytest -q -p no:cacheprovider --cov=proctoring_api.domain --cov-branch '
                f'--cov-report=json:"{cov}" --cov-report=term', SALIDA / "coverage-output.txt")
    # La salida no debe llevar rutas del equipo de quien corre la prueba.
    salida_cov = SALIDA / "coverage-output.txt"
    salida_cov.write_text(salida_cov.read_text(encoding="utf-8").replace(str(RAIZ), "<repo>"), encoding="utf-8")
    c2 = subprocess.run("uv run -q --with radon radon cc -j src", cwd=API, shell=True, capture_output=True, text=True)
    (SALIDA / "radon-cc.json").write_text(c2.stdout, encoding="utf-8")
    bloques = [b for archivo in json.loads(c2.stdout).values() if isinstance(archivo, list) for b in archivo]
    funciones = [b for b in bloques if b["type"] in ("function", "method")]
    media = sum(b["complexity"] for b in funciones) / len(funciones)
    peores = sorted(funciones, key=lambda b: b["complexity"], reverse=True)[:5]

    total = json.loads(cov.read_text(encoding="utf-8"))["totals"]
    filas = [
        "| Métrica | Valor | Meta | Evaluación |", "|---|---:|---|---|",
        f"| Cobertura de líneas del dominio | {total['percent_covered_display']} % | ≥ 80 % | "
        f"{'Cumple' if total['percent_covered'] >= 80 else 'No cumple'} |",
        f"| Ramas del dominio cubiertas | {total['covered_branches']} de {total['num_branches']} | — | — |",
        f"| Complejidad ciclomática media ({len(funciones)} funciones) | {media:.2f} (rango {rango(media)}) | rango A | "
        f"{'Cumple' if rango(media) == 'A' else 'No cumple'} |",
    ]
    mutacion = []
    if Path(args.mutmut).exists():
        shutil.copy2(args.mutmut, SALIDA / "mutmut.json")
        m = json.loads(Path(args.mutmut).read_text(encoding="utf-8"))["total"]
        puntaje = 100 * m["killed"] / m["total"]
        filas.append(f"| Puntaje de mutación del dominio (mutmut, corrida del 27/11) | {puntaje:.1f} % ({m['killed']}/{m['total']}) | "
                     f"≥ 90 % | {'Cumple' if puntaje >= 90 else 'No cumple'} |")
        mutacion = ["", "La mutación se corrió el 27/11/2026 (mutmut 3.3.1, horas de cómputo); `mutmut.json` explica cada mutante "
                    "que sobrevive."]
    texto = [
        "# CODE-QUALITY — Cobertura del dominio, complejidad ciclomática y mutación de la API", "",
        "- **Qué cubre:** el código de la API (services/api): toda su suite para la cobertura del dominio y el análisis estático "
        "para la complejidad.",
        "- **Código:** tests/calidad/metricas_codigo.py",
        "",
        "## Resultados", "", *filas, *mutacion, "",
        "## Funciones más complejas", "", "| Función | Complejidad | Rango |", "|---|---:|---|",
        *[f"| `{b.get('classname', '') + '.' if b.get('classname') else ''}{b['name']}` | {b['complexity']} | {b['rank']} |" for b in peores],
        "",
    ]
    (SALIDA / "report.md").write_text("\n".join(texto), encoding="utf-8")
    print(SALIDA, c1)
    return c1


if __name__ == "__main__":
    raise SystemExit(main())
