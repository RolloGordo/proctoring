# EFFICACY-GAZE — Mirada fuera de pantalla: modelo y regla de la web sobre fotos con la pose de la cabeza conocida

- **Qué cubre:** El modelo de rostro de la web y las reglas de vision-core.ts (giro de la cabeza y ojos).
- **Código:** `tests/eficacia/mirada.py`, `tests/eficacia/mirada/regla.ts`, `apps/web/src/supervision/detectores/vision-core.ts`
- **Cómo se repite:** `python tests/evidencia.py EFFICACY-GAZE --corridas 3`
- **Requiere:** internet la primera vez (descarga Pointing'04, ~440 MB) y Node

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-16 08:02 | `96180b0` | medición completa (metas en report.md) | — | 60.3 s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-16 08:03 | `96180b0` | medición completa (metas en report.md) | — | 58.7 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-16 08:04 | `96180b0` | medición completa (metas en report.md) | — | 58.5 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

