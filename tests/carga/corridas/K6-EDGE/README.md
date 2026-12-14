# K6-EDGE — El borde de producción con 250 visitantes, 60 peticiones/s a la API y las defensas (k6)

- **Qué cubre:** Solo lectura de producción: la página con sus recursos, `/health`, CORS y las defensas (413, 404, 401, cabeceras). No crea datos ni entra al examen.
- **Código:** `tests/carga/k6/borde.js`, `tests/carga/k6/borde_remoto.sh`
- **Cómo se repite:** `python tests/evidencia.py K6-EDGE --corridas 3`
- **Requiere:** acceso SSH al VPS (k6 corre allí en Docker)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 00:00 | `a1aebb1` | 40.668 peticiones, 0 errores; 2 de 5 umbrales de latencia no se cumplen | — | — s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-14 21:19 | `3a59a3a` | medición completa (metas en report.md) | — | 249.9 s | sí | — |
| [corrida-03](corrida-03/report.md) | 2026-12-14 21:24 | `3a59a3a` | medición completa (metas en report.md) | — | 246.2 s | sí | — |

## Resultado consolidado

3 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-03).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

