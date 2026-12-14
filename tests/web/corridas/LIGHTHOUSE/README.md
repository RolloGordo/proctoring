# LIGHTHOUSE — Lighthouse sobre las páginas públicas de producción, en escritorio y móvil

- **Qué cubre:** La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen ni a las pantallas con sesión.
- **Código:** `tests/web/lighthouse.sh`
- **Cómo se obtuvo:** `bash tests/web/lighthouse.sh <salida>`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 00:00 | `a1aebb1` | medición completa | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

