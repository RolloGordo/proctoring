# UNIT-DESKTOP — App de escritorio: kiosco, pantallas, procesos, protocolo

- **Qué cubre:** Proceso principal de la app de escritorio aislado (vitest); sin Electron ni API.
- **Código:** `apps/desktop/src`
- **Cómo se repite:** `python tests/evidencia.py UNIT-DESKTOP --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 04:08 | `58e0379` | pasa | 65/65 | 3.4 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:05 | `3a59a3a` | pasa | 65/65 | 3.0 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:05 | `3a59a3a` | pasa | 65/65 | 2.2 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **65 de 65 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

