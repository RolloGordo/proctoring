# INTEGRATION — Fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime

- **Qué cubre:** Todos los servicios reales del entorno aislado: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA (transcripción, similitud y rostro) y Realtime; un estudiante a la vez.
- **Código:** `tests/integracion/test_integracion.py`
- **Cómo se repite:** `python tests/evidencia.py INTEGRATION --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 01:03 | `543fad1` | pasa | 18/18 | 66.6 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:14 | `3a59a3a` | pasa | 18/18 | 75.1 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:15 | `3a59a3a` | pasa | 18/18 | 76.7 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **18 de 18 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

