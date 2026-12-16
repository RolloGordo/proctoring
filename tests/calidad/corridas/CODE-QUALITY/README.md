# CODE-QUALITY — Cobertura del dominio, complejidad ciclomática y mutación de la API

- **Qué cubre:** El código de la API: toda su suite para la cobertura del dominio y el análisis estático para la complejidad.
- **Código:** `tests/calidad/metricas_codigo.py`
- **Cómo se repite:** `python tests/evidencia.py CODE-QUALITY --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 22:02 | `f1e45a3` | medición completa | — | — s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-14 21:07 | `3a59a3a` | medición completa (metas en report.md) | — | 91.7 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-14 21:08 | `3a59a3a` | medición completa (metas en report.md) | — | 89.5 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

