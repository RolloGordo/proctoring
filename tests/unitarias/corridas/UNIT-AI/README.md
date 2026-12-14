# UNIT-AI — Servicio de IA: transcripción, worker de audio, verificación facial (con dobles)

- **Qué cubre:** Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos.
- **Código:** `services/ai/tests`
- **Cómo se repite:** `python tests/evidencia.py UNIT-AI --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 01:09 | `b5bf2db` | pasa | 229/235 | 11.3 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: 229 de 235 casos pasaron en todas.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

