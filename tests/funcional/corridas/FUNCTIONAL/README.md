# FUNCTIONAL — Cada funcionalidad contra su requisito

- **Qué cubre:** La API por HTTP contra el entorno aislado, un requisito por caso; sin cámara ni audio reales.
- **Código:** `tests/funcional/test_funcional.py`
- **Cómo se repite:** `python tests/evidencia.py FUNCTIONAL --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 18:15 | `5147e95` | pasa | 28/28 | 61.1 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: **28 de 28 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

