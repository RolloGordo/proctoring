# EFFICACY-DESKTOP — Pérdida de foco y procesos sospechosos: la app de escritorio real con situaciones provocadas

- **Qué cubre:** El proceso principal de la app de escritorio: su detector de foco y su monitor de procesos.
- **Código:** `tests/eficacia/escritorio.py`, `tests/eficacia/escritorio/arnes.cjs`, `apps/desktop/src/main/index.ts`, `apps/desktop/src/main/processes.ts`
- **Cómo se repite:** `python tests/evidencia.py EFFICACY-DESKTOP --corridas 3`
- **Requiere:** Windows y la app compilada (npm run build en apps/desktop)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-16 08:02 | `96180b0` | medición completa (metas en report.md) | — | 602.5 s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-16 08:12 | `96180b0` | medición completa (metas en report.md) | — | 604.1 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-16 08:22 | `96180b0` | medición completa (metas en report.md) | — | 604.1 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

