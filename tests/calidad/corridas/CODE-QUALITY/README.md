# CODE-QUALITY — Cobertura del dominio, complejidad ciclomática y mutación de la API

- **Qué cubre:** El código de la API: toda su suite de pruebas para la cobertura del dominio y el análisis estático para la complejidad.
- **Código:** `tests/calidad/metricas_codigo.py`
- **Cómo se obtuvo:** `python tests/calidad/metricas_codigo.py pruebas-out/mutmut.json`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 22:02 | `f1e45a3` | medición completa | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

