# Eficacia: mirada fuera de pantalla

face_landmarker.task de la web (MediaPipe para Python); regla vision-core.ts: |yaw| > 25° o reglaOjos con LIMITES_OJOS_POR_DEFECTO (sin calibrar). 4650 fotos de Pointing'04 Head Pose (copia HF StevenLe456/head-pose, archivo 1 de 3).

Verdad: mira fuera si el giro o la inclinación de la cabeza es de 30° o más; mira la pantalla si los dos son de 15° o menos.

| Medición | N | VP | FN | FP | VN | Accuracy | FPR | Sensibilidad | Meta (acc ≥ 80 %, FPR < 20 %) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Regla completa (cabeza u ojos), fotos con rostro | 3922 | 2527 | 945 | 17 | 433 | 75,47 % | 3,78 % | 72,78 % | no |
| Solo el giro de la cabeza | 3922 | 2221 | 1251 | 5 | 445 | 67,98 % | 1,11 % | 63,97 % | no |
| Solo giro horizontal (sin inclinación) | 581 | 351 | 80 | 1 | 149 | 86,06 % | 0,67 % | 81,44 % | sí |
| Todas, sin rostro = no detectado | 4650 | 2527 | 1673 | 17 | 433 | 63,66 % | 3,78 % | 60,17 % | no |

Sin rostro detectado: 728 fotos (pan -45: 1, pan -60: 13, pan -75: 85, pan -90: 149, pan 0: 52, pan 30: 5, pan 45: 23, pan 60: 72, pan 75: 136, pan 90: 192). Con la cabeza de perfil el modelo deja de ver la cara; en el examen eso dispara «rostro ausente», no «mirada».

Cada foto se evalúa sola; el detector real además exige 3 s seguidos, lo que reduce las falsas alarmas por parpadeos y gestos breves. Sin calibración (la del examen ajusta el centro y la línea base de los ojos).
