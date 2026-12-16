# EFFICACY-IDENTITY — Verificación de identidad: motor y umbral de producción sobre los 6.000 pares de LFW

- **Qué cubre:** El motor facial del worker (YuNet + SFace int8) con el umbral de la API, sobre fotos públicas.
- **Código:** `tests/eficacia/identidad.py`, `services/ai/vision/opencv_sface.py`, `services/api/src/proctoring_api/domain/identity.py`
- **Cómo se repite:** `python tests/evidencia.py EFFICACY-IDENTITY --corridas 3`
- **Requiere:** internet la primera vez (descarga LFW, ~230 MB)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-16 07:52 | `96180b0` | medición completa (metas en report.md) | — | 283.2 s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-16 07:57 | `96180b0` | medición completa (metas en report.md) | — | 276.1 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-16 08:01 | `96180b0` | medición completa (metas en report.md) | — | 264.6 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

