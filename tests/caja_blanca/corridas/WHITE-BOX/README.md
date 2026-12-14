# WHITE-BOX — Caminos básicos de las reglas críticas, con cobertura de ramas

- **Qué cubre:** Las reglas críticas del dominio y el limitador de peticiones, aisladas, con cobertura de ramas.
- **Código:** `tests/caja_blanca/test_caja_blanca.py`
- **Cómo se repite:** `python tests/evidencia.py WHITE-BOX --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 23:48 | `bd1aedb` | pasa | 83/83 | 4.4 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: 83 de 83 casos pasaron en todas.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

