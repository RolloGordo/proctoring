# K6-EDGE — El borde de producción con 250 visitantes, 60 peticiones/s a la API y las defensas bajo carga (k6)

- **Qué cubre:** Solo lectura de producción: la página con todos sus recursos, `/health` de la API, el preflight de CORS y las defensas (413, 404 de archivos sensibles, 401 con token falso, cabeceras). No crea cuentas ni datos y no entra al examen.
- **Código:** `tests/carga/k6/borde.js`
- **Cómo se obtuvo:** `docker run --rm --network host grafana/k6:0.57.0 run -e WEB=https://proctoring-upao.me -e API=https://api.proctoring-upao.me /k6/borde.js`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 00:00 | `a1aebb1` | 40.668 peticiones, 0 errores; 2 de 5 umbrales de latencia no se cumplen | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

