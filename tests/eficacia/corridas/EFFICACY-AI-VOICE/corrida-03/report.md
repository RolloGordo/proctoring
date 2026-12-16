# Eficacia: consulta a un asistente de IA por voz

## Lo que está desplegado

| Worker | AUDIO_SYNTHETIC_MODE | ASR | Similitud |
|---|---|---|---|
| 1 | sin definir (= disabled) | faster-whisper small | onnx-int8 |
| 2 | sin definir (= disabled) | faster-whisper small | onnx-int8 |

El detector de voz sintética **no está activo** en producción. La alerta exige similitud **y** voz sintética, así que hoy no puede dispararse: de 20 lecturas del enunciado, 0 habrían dado alerta. El habla sí se reporta sola (`speech_detected`, severidad media), con su audio y su transcripción para el docente.

## La condición de similitud (≥ 0,6)

Modelo de producción (onnx-int8, vocabulario es_en) en un contenedor desechable con la imagen de los workers; transcripciones reales de faster-whisper small (asr-comparison.json, 04/11/2026).

| Medición | N | VP | FN | FP | VN | Accuracy | FPR | Sensibilidad | Meta (acc ≥ 80 %, FPR < 20 %) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Todas las lecturas y la habla ajena | 112 | 10 | 10 | 0 | 92 | 91,07 % | 0,00 % | 50,00 % | sí |
| Lectura: bajaylejos | 16 | 1 | 3 | 0 | 12 | 81,25 % | 0,00 % | 25,00 % | sí |
| Lectura: base | 16 | 4 | 0 | 0 | 12 | 100,00 % | 0,00 % | 100,00 % | sí |
| Lectura: lejos | 16 | 4 | 0 | 0 | 12 | 100,00 % | 0,00 % | 100,00 % | sí |
| Lectura: ruido | 16 | 1 | 3 | 0 | 12 | 81,25 % | 0,00 % | 25,00 % | sí |
| Lectura: voz baja | 16 | 0 | 4 | 0 | 12 | 75,00 % | 0,00 % | 0,00 % | no |

Ojo con la accuracy: hay 92 negativos y 20 positivos, así que sale alta aunque la mitad de las lecturas no superen el umbral. La cifra que importa aquí es la **sensibilidad**. Una sola persona (P01) y 4 enunciados: sirve para ver dónde falla (voz baja, ruido), no para generalizar. El fallo viene de la transcripción: con voz baja faster-whisper `small` casi no reconoce palabras.
