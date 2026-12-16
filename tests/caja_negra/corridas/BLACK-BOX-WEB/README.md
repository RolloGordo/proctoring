# BLACK-BOX-WEB — La interfaz con Playwright: particiones y valores límite de cada formulario, con captura de cada mensaje

- **Qué cubre:** La web real en Chromium (formularios de registro, examen, ajustes y curso) contra una API en memoria; sin base de datos, cámara ni audio.
- **Código:** `tests/caja_negra/test_caja_negra_web.py`
- **Cómo se repite:** `python tests/evidencia.py BLACK-BOX-WEB --corridas 3`
- **Requiere:** Node y uv en el equipo (levanta una API en memoria y la web en modo prueba; no toca producción)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-14 21:01 | `d33cbca` | pasa | 25/25 | 48.9 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:02 | `3a59a3a` | pasa | 25/25 | 50.8 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:03 | `3a59a3a` | pasa | 25/25 | 54.2 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **25 de 25 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

