# LOAD — Exámenes completos con 60, 300 y 1.020 estudiantes a la vez (Locust)

- **Qué cubre:** Solo la API por HTTP, como la usa un examen real: ingreso con código, sala de espera, preguntas, respuestas, señales JSON y entrega, más el docente refrescando la sala y las alertas. **No** incluye cámara, audio, transcripción ni Realtime: los 1.020 estudiantes no son «con todo encendido». Eso lo miden STRESS-STEPS (todos los servicios) y AI-VOICE-QUEUE (la voz).
- **Código:** `—`
- **Cómo se obtuvo:** `python tests/evidencias/importar_previas.py pruebas-out/ev  (corrida original: tests/carga/locustfile.py, tests/carga/preparar.py, tests/carga/recursos.py, tests/carga/docker-compose.carga.yml, tests/carga/nginx.conf, tests/evidencias/ev_carga.py.)`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-02 00:00 | `2d424f5` | medición completa (metas en summary.md) | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

