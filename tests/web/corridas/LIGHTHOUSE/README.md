# LIGHTHOUSE — Lighthouse sobre las páginas públicas de producción, escritorio y móvil

- **Qué cubre:** La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen.
- **Código:** `tests/web/lighthouse.sh`
- **Cómo se repite:** `python tests/evidencia.py LIGHTHOUSE --corridas 3`
- **Requiere:** acceso a internet (producción, solo lectura) y Chrome

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 00:00 | `a1aebb1` | medición completa | — | — s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-14 21:13 | `3a59a3a` | medición completa (metas en report.md) | — | 155.9 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-14 21:15 | `3a59a3a` | medición completa (metas en report.md) | — | 146.3 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

