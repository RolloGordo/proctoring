# UNIT-WEB — Web (docente y examen): lógica y componentes

- **Qué cubre:** Lógica y componentes de la web aislados (vitest); sin navegador real ni API.
- **Código:** `apps/web/src`
- **Cómo se repite:** `python tests/evidencia.py UNIT-WEB --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 04:08 | `58e0379` | pasa | 390/390 | 10.0 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:05 | `3a59a3a` | pasa | 390/390 | 8.2 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:05 | `3a59a3a` | pasa | 390/390 | 8.2 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **390 de 390 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

