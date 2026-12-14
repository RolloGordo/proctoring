# K6-STRESS — Pico de 600 ingresos en el mismo segundo, reglas de los 5 presets y rampa de 100 a 900 señales/s (k6)

- **Qué cubre:** La API por HTTP: ingreso, señales de supervisión y lectura del docente. Sin cámara, audio ni web.
- **Código:** `tests/carga/k6/estres.js, tests/carga/completa/sembrar.py`
- **Cómo se obtuvo:** `docker run grafana/k6:0.57.0 run /k6/estres.js (paso k6-estres de ~/bateria.sh)`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-11-18 00:00 | `c5861ba` | medición completa | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

