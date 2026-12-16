# EFFICACY-AI-VOICE — Consulta a IA por voz: configuración de producción y condición de similitud con su modelo

- **Qué cubre:** La configuración de los workers de producción y su modelo de similitud con el enunciado.
- **Código:** `tests/eficacia/voz.py`, `services/ai/audio_runtime.py`, `services/api/src/proctoring_api/domain/audio_analysis.py`
- **Cómo se repite:** `python tests/evidencia.py EFFICACY-AI-VOICE --corridas 3`
- **Requiere:** acceso SSH al VPS (lee la configuración de los workers y usa su imagen)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-16 07:48 | `96180b0` | medición completa (metas en report.md) | — | 17.0 s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-16 07:48 | `96180b0` | medición completa (metas en report.md) | — | 14.7 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-16 07:48 | `96180b0` | medición completa (metas en report.md) | — | 18.9 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

