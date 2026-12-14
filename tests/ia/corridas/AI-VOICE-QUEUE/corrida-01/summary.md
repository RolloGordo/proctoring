# AI-VOICE-QUEUE — Cola de IA por voz con worker real (faster-whisper small): ráfagas de 1, 5, 10 y 30 audios

- **Tipo:** Rendimiento del servicio de IA
- **Fecha de la corrida:** 2026-11-18 · commit `c5861ba`
- **Qué cubre:** El camino completo de la voz: subida del audio a Storage, evento `speech_detected` por la API, cola en Redis, worker de IA real (transcripción faster-whisper small + similitud con el enunciado) y el análisis guardado en la base. Sin cámara.
- **Entorno:** Entorno aislado en el VPS de producción (Contabo, 6 vCPU, 12 GB): Supabase local, 3 réplicas de la API (1 CPU y 512 MB cada una), Redis y 2 workers de IA de producción. La producción siguió encendida en la misma máquina.
- **Código:** tests/carga/completa/ia_audio.py, services/ai/tasks.py, services/ai/audio_runtime.py
- **Comando:** `uv run python completa/ia_audio.py (paso ia de ~/bateria.sh)`
- **Resultado:** medición completa (meta: alerta de IA por voz < 10 s; no se cumple)

## Ráfagas (tabla 5.3 del informe)

| Audios a la vez | Analizados | Proceso p50 | Espera en cola p95 | Total p95 | Bajo 10 s | Último terminado |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1/1 | 36,4 s | 386 ms | 36,8 s | 0/1 | 37,7 s |
| 1 | 1/1 | 23,5 s | 374 ms | 23,9 s | 0/1 | 25,1 s |
| 1 | 1/1 | 18,8 s | 1,3 s | 20,1 s | 0/1 | 20,8 s |
| 5 | 5/5 | 22,6 s | 40,9 s | 64,2 s | 0/5 | 65,2 s |
| 10 | 10/10 | 22,7 s | 96,5 s | 122,2 s | 0/10 | 124,3 s |
| 30 | 30/30 | 25,0 s | 342,1 s | 376,7 s | 0/30 | 405,9 s |

Las tres primeras filas son la misma ráfaga de un audio, repetida.

## Discriminación semántica

| Audio | Similitud con el enunciado |
|---|---:|
| ajeno | 0.38 |
| enunciado | 0.82 |
| enunciado-largo | 0.70 |

El umbral de alerta es 0,60: el audio ajeno queda por debajo y los enunciados leídos por encima.

## En producción (análisis reales guardados en la base)

| Día | Audios | p50 | p95 |
|---|---:|---:|---:|
| 18/11/2026 | 5 | 36,1 s | 71,3 s |
| 14/11/2026 | 96 | 16,7 s | 88,2 s |
| 07/11/2026 | 6 | 51,5 s | 175,7 s |
| 06/11/2026 | 16 | 52,8 s | 56,6 s |
| 04/11/2026 | 15 | 51,1 s | 52,3 s |

**Después:** el 11/12/2026 los hilos de faster-whisper pasaron a seguir el límite de CPU del contenedor (antes, siempre 4). Con eso, un audio de 5 s tarda 9,4 s de punta a punta con un estudiante (ver [STRESS-STEPS](../../../../carga/corridas/STRESS-STEPS/README.md) e [INTEGRATION](../../../../integracion/corridas/INTEGRATION/README.md), caso IN-11).

## Archivos de esta carpeta

- `humo-ia.json`
- `ia-recursos.csv`
- `ia.json`
- `prod-audio.json`
