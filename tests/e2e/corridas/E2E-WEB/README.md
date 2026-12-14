# E2E-WEB — Docente y estudiante en navegadores reales

- **Qué cubre:** La web en Chromium real (docente y estudiante) contra el entorno aislado; sin la app de escritorio ni cámara física.
- **Código:** `tests/e2e/test_e2e_web.py`
- **Cómo se repite:** `python tests/evidencia.py E2E-WEB --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA y la web de carga (tests/carga/video/web-local.sh)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 18:18 | `5147e95` | pasa | 15/15 | 71.3 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: **15 de 15 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

