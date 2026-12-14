# AI-MODELS — Codificador de similitud (PyTorch frente a ONNX FP32/INT8 y vocabulario es_en) y cola con worker real

- **Qué cubre:** Los modelos de IA aislados del resto del sistema: carga, memoria, latencia y fidelidad del codificador de similitud, y el worker real de la cola bajo distintos límites de CPU y memoria. No pasa por la API ni por la web.
- **Código:** `services/ai/spikes/ (export_onnx_minilm, measure_queue_worker.py, stage0_docker_limits.py)`
- **Cómo se obtuvo:** `scripts de services/ai/spikes; resultados originales en services/ai/results/`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-11-06 00:00 | `b2dd8de` | medición completa | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

