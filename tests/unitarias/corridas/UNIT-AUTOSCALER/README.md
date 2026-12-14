# UNIT-AUTOSCALER — Autoescalador del VPS

- **Qué cubre:** El autoescalador aislado, con Docker simulado.
- **Código:** `deploy/autoescalado/test_autoescalador.py`
- **Cómo se repite:** `python tests/evidencia.py UNIT-AUTOSCALER --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 23:47 | `bd1aedb` | pasa | 7/7 | 2.4 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: 7 de 7 casos pasaron en todas.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

