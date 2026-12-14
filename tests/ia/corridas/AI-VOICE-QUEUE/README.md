# AI-VOICE-QUEUE — Cola de IA por voz con worker real (faster-whisper small): ráfagas de 1, 5, 10 y 30 audios

- **Qué cubre:** El camino completo de la voz: subida del audio a Storage, evento `speech_detected` por la API, cola en Redis, worker de IA real (transcripción faster-whisper small + similitud con el enunciado) y el análisis guardado en la base. Sin cámara.
- **Código:** `tests/carga/completa/ia_audio.py, services/ai/tasks.py, services/ai/audio_runtime.py`
- **Cómo se obtuvo:** `uv run python completa/ia_audio.py (paso ia de ~/bateria.sh)`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-11-18 00:00 | `c5861ba` | medición completa (meta: alerta de IA por voz < 10 s; no se cumple) | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

