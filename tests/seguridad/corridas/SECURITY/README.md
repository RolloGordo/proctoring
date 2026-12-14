# SECURITY — Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones

- **Qué cubre:** La API, PostgREST y Auth del entorno aislado, con tokens reales y falsos; sin web.
- **Código:** `tests/seguridad/test_seguridad.py`
- **Cómo se repite:** `python tests/evidencia.py SECURITY --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 18:13 | `5147e95` | pasa | 41/41 | 18.1 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:16 | `3a59a3a` | pasa | 41/41 | 18.0 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:16 | `3a59a3a` | falla | 32/41 | 17.3 s | no | El límite de registro (20 peticiones por minuto por IP) todavía contaba las de la corrida-02, lanzada 13 s antes: el sistema respondió bien (429), pero la prueba no midió lo que debía. Desde el commit 99c8cb4 hay 70 s de pausa entre corridas de esta batería. |
| [corrida-04](corrida-04/summary.md) | 2026-12-14 21:33 | `99c8cb4` | falla | 40/41 | 14.3 s | no | Error de la prueba, no del sistema: SEC-13 registraba siempre el mismo código de estudiante y la base ya lo tenía de la corrida anterior, así que la segunda vez respondió con razón «ya registrado». Ahora cada cuenta lleva un código nuevo. |
| [corrida-05](corrida-05/summary.md) | 2026-12-14 21:37 | `3fad7b6` | pasa | 41/41 | 16.6 s | sí | — |
| [corrida-06](corrida-06/summary.md) | 2026-12-14 21:38 | `3fad7b6` | pasa | 41/41 | 14.6 s | sí | — |

## Resultado consolidado

Sobre las **4 corridas válidas**: **41 de 41 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

