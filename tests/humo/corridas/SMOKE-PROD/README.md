# SMOKE-PROD — Producción, solo lectura: dominios, salud, cabeceras

- **Qué cubre:** Producción, solo lectura: la web, `/health` de la API, cabeceras y CORS.
- **Código:** `tests/humo/test_humo.py`
- **Cómo se repite:** `python tests/evidencia.py SMOKE-PROD --corridas 3`
- **Requiere:** acceso a internet (producción, solo lectura)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 23:49 | `bd1aedb` | pasa | 33/33 | 67.8 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: 33 de 33 casos pasaron en todas.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

