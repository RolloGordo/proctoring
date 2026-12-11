# AI-MODELS — Codificador de similitud (PyTorch frente a ONNX FP32/INT8 y vocabulario es_en) y cola con worker real

- **Tipo:** Rendimiento de los modelos de IA
- **Fecha de la corrida:** 2026-11-06 · commit `b2dd8de`
- **Qué cubre:** Los modelos de IA aislados del resto del sistema: carga, memoria, latencia y fidelidad del codificador de similitud, y el worker real de la cola bajo distintos límites de CPU y memoria. No pasa por la API ni por la web.
- **Entorno:** PC de desarrollo y contenedores Docker con límites de memoria y CPU (detalle en cada JSON).
- **Código:** services/ai/spikes/ (export_onnx_minilm, measure_queue_worker.py, stage0_docker_limits.py)
- **Comando:** `scripts de services/ai/spikes; resultados originales en services/ai/results/`
- **Resultado:** medición completa

## Codificador de similitud (tabla 5.4 del informe)

| Variante | Vocabulario | Disco | RSS | Carga | Primera similitud | Coseno medio vs PyTorch |
|---|---:|---:|---:|---:|---:|---:|
| PyTorch FP32 (línea base) | 250.002 | 448,8 MiB | 1.094 MiB | 5,20 s | 18,6 ms | 1,0000 |
| ONNX FP32 completo | 250.002 | 448,5 MiB | 864 MiB | 2,01 s | 17,6 ms | 1,0000 |
| ONNX FP32 es_en | 90.525 | 214,8 MiB | 423 MiB | 0,75 s | 19,3 ms | 1,0000 |
| ONNX INT8 completo | 250.002 | 112,7 MiB | 486 MiB | 0,82 s | 8,9 ms | 0,9887 |
| ONNX INT8 es_en (producción) | 90.525 | 54,2 MiB | 221 MiB | 0,36 s | 8,8 ms | 0,9887 |

Producción usa ONNX INT8 con el vocabulario podado a español e inglés: el mismo resultado (coseno 0,99 frente a PyTorch) con una quinta parte de la memoria.

**Nota de trazabilidad:** la tabla 5.4 de la versión anterior del informe tenía RSS y latencias de otra corrida que no está en el repositorio. Las de esta tabla salen de `onnx-minilm-experiment.json` (`host_isolated_subprocess_memory`); el disco y el coseno coinciden.

## Cola con worker real bajo límites

| Caso | Memoria | CPU | Trabajos | p50 | p90 | OOM |
|---|---|---:|---:|---:|---:|---|
| deepgram_onnx_int8_512m_1cpu | 512m | 1.0 | 20/20 | 2.0272 s | 3.091 s | no |
| deepgram_onnx_int8_512m_05cpu | 512m | 0.5 | 20/20 | 2.6565 s | 3.9409 s | no |
| deepgram_onnx_int8_1g_1cpu | 1g | 1.0 | 20/20 | 1.999 s | 2.5716 s | no |
| deepgram_onnx_int8_1g_05cpu | 1g | 0.5 | 20/20 | 2.4607 s | 4.6204 s | no |
| whisper_small_onnx_int8_512m_1cpu_oom_check | 512m | 1.0 | 0/2 | None s | None s | sí |
| whisper_small_onnx_int8_1g_1cpu | 1g | 1.0 | 6/6 | 32.1782 s | 37.6957 s | no |
| torch_deepgram_512m_1cpu_oom_check | 512m | 1.0 | 0/2 | None s | None s | sí |
| deepgram_onnx_int8_512m_01cpu | 512m | 0.1 | 6/6 | 6.9638 s | 13.7905 s | no |
| deepgram_onnx_int8_512m_025cpu | 512m | 0.25 | 6/6 | 3.1075 s | 3.8516 s | no |
| whisper_base_onnx_int8_1g_1cpu | 1g | 1.0 | 6/6 | 8.3013 s | 11.4413 s | no |
| whisper_base_onnx_int8_1g_2cpu | 1g | 2.0 | 6/6 | 4.6812 s | 6.8144 s | no |

## Archivos de esta carpeta

- `asr-comparison.json`
- `onnx-minilm-experiment.json`
- `real-worker-queue-benchmark.json`
- `stage0-docker-limits.json`
