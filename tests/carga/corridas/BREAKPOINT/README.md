# BREAKPOINT — Examen completo por HTTP de 250 a 3.000 estudiantes hasta que cae, con el autoescalador sumando réplicas

- **Qué cubre:** Solo la API por HTTP (examen completo con Locust, sin cámara ni voz) con el autoescalador de producción sobre las réplicas del entorno aislado: cuántos estudiantes caben antes de que caiga.
- **Código:** `tests/carga/quiebre.py`, `tests/carga/locustfile.py`, `deploy/autoescalado/autoescalador.py`
- **Cómo se repite:** `python tests/evidencia.py BREAKPOINT --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-14 22:26 | `e3da247` | medición completa (metas en report.md) | — | 332.2 s | no | Inválida por un error de la prueba, no del sistema: Locust corrió con --processes 3 y cada proceso asignaba estudiantes desde el inicio de la misma lista, así que hasta tres usuarios virtuales eran el mismo estudiante. Eso produjo 400 al entregar dos veces, 403 al guardar después de entregar y 429 al admitir repetido. Se quitó --processes (un solo proceso, como en las corridas de carga del 02/12, que llegaron a 1.020). |
| [corrida-02](corrida-02/report.md) | 2026-12-14 23:46 | `539e7de` | medición completa (metas en report.md) | — | 1633.4 s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-02).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

