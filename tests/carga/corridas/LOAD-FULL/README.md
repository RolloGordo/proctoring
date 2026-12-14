# LOAD-FULL — Examen completo de 60 a 540 estudiantes, todos los módulos y 20 minutos seguidos (Locust)

- **Qué cubre:** La API por HTTP como la usa un examen real (ingreso con código, sala de espera, preguntas, respuestas, señales JSON de todos los módulos y entrega) y el docente refrescando la sala y las alertas. **No** incluye cámara, audio ni transcripción: eso lo miden STRESS-STEPS y AI-VOICE-QUEUE.
- **Código:** `tests/carga/locustfile.py, tests/carga/recursos.py, tests/carga/completa/informe_completo.py`
- **Cómo se obtuvo:** `~/bateria.sh en el VPS (pasos bc-*); informe: uv run python completa/informe_completo.py resultados/`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-11-18 00:00 | `c5861ba` | medición completa (metas en informe.html) | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

