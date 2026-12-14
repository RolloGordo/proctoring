# Pruebas del servicio de IA

Rendimiento de la IA por voz y de sus modelos: la cola con el worker real (transcripción y similitud) y el
codificador de similitud (PyTorch frente a ONNX). El código está en `services/ai/` y en
`tests/carga/completa/ia_audio.py`.

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [AI-VOICE-QUEUE](corridas/AI-VOICE-QUEUE/README.md) | 1 | 1 | medición completa (meta: alerta de IA por voz < 10 s; no se cumple) |
| [AI-MODELS](corridas/AI-MODELS/README.md) | 1 | 1 | medición completa |

<!-- corridas:fin -->
