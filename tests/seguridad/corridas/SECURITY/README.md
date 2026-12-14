# SECURITY — Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones

- **Qué cubre:** La API, PostgREST y Auth del entorno aislado, con tokens reales y falsos; sin web.
- **Código:** `tests/seguridad/test_seguridad.py`
- **Cómo se repite:** `python tests/evidencia.py SECURITY --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 18:13 | `5147e95` | pasa | 41/41 | 18.1 s | sí | — |

## Resultado consolidado

Sobre la única corrida válida: **41 de 41 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

