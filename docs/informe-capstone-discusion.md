# Discusión de resultados

Esta discusión se apoya en los resultados del informe técnico (sección 5), que resume las corridas registradas en tests/<tipo>/corridas/ del repositorio. Aquí no se repiten las mediciones: se contrastan con los objetivos del proyecto y con otros trabajos.

## Resultados frente a los objetivos SMART

**Tabla 1.** *Objetivos medibles: resultado, evidencia y evaluación*

| Objetivo | Resultado obtenido | Evidencia | Evaluación |
|---|---|---|---|
| OE1 · Accuracy ≥ 80 % y FPR < 20 % por módulo | No medido con datos etiquetados: las baterías comprueban que cada detector emite su señal con la severidad correcta, no su exactitud frente a casos reales. | — | Pendiente |
| OE2 · Alerta de navegador o cámara al docente < 5 s | 0,19 s desde el evento hasta la fila en la pantalla del docente (Realtime) | tests/integracion/corridas/INTEGRATION/corrida-03/results.json, caso IN-14 | Cumple |
| OE3 · Alerta de IA por voz < 10 s | 12,3 s en integración sin carga; p95 de 9,4 s con 1 estudiante en el estrés | tests/integracion/corridas/INTEGRATION/corrida-03/results.json (IN-11); tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json | No cumple |
| OE4 · Verificación facial P90 < 500 ms | P90 de 549 ms del modelo con 1 estudiante, rostro real | tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json, clave «rostro» | No cumple |
| Disponibilidad | MTTR de una réplica 1,40 s; sin fallas de la API en 808 h | tests/carga/corridas/AVAILABILITY/corrida-02/metrics.json | Cumple |

OE2 se cumple con amplio margen porque Supabase Realtime empuja la fila nueva de alerts por WebSocket sin que la web consulte. OE3 y OE4 dependen del worker de IA en CPU: la transcripción con Whisper small y el modelo de rostro corren en 2 vCPU por worker. Durante estas pruebas se encontró que faster-whisper usaba siempre 4 hilos en contenedores limitados a 2 CPU, y que esa competencia elevaba la transcripción de un fragmento de 5 s de ~9 s a ~14 s (services/ai/audio_runtime.py, función asr_local_threads, commit 4d9852e). La corrección acerca la voz a la meta, pero con más estudiantes la cola de audio crece linealmente: el número de workers de IA, y no la API, es lo primero que hay que escalar.

OE1 no se puede dar por cumplido ni por incumplido: medir accuracy y FPR exige grabaciones reales y etiquetadas de personas que miran fuera, se ausentan, hablan o consultan un asistente. Se propone un protocolo de grabación con voluntarios para cerrarlo.

## Comparación con otros trabajos y estándares

**Tabla 2.** *Comparación de los resultados con otros trabajos y estándares*

| Aspecto | Referencia | Este proyecto | Lectura |
|---|---|---|---|
| Tiempo de respuesta percibido | Nielsen (1993): 1 s mantiene el flujo; 10 s es el límite de la atención | Alerta al docente en 0,19 s; análisis de voz en 12,3 s | La alerta está muy por debajo de 1 s; el análisis de voz todavía supera los 10 s |
| Carga de la web | web.dev: LCP ≤ 2,5 s es «bueno» | LCP de la portada: 0.7 s en escritorio y 3.6 s en móvil simulado (4G lenta) | Bueno en escritorio; en móvil lento queda por encima |
| Supervisión con hardware | Atoum et al. (2017): cámara frontal, cámara vestible y micrófono, 24 sujetos | Solo la cámara del equipo y el micrófono; detección en el cliente | Menor costo de adopción; falta medir la exactitud con datos propios |
| Decisión humana | Atoum et al. (2017) clasifica automáticamente el comportamiento como trampa | El sistema calcula un riesgo desglosado por señal y nunca decide: la decisión es del docente, con justificación | Alineado con un enfoque de auditor y no de juez |

Fuente: código las baterías citadas en este capítulo; evidencia tests/integracion/corridas/INTEGRATION/corrida-03/results.json (IN-11, IN-14) y tests/web/corridas/LIGHTHOUSE/corrida-03/.

# Conclusiones

- Todas las pruebas están programadas en tests/ (o en la suite de cada servicio) y su evidencia, generada por la propia ejecución, está en docs/evidence con el comando, el commit y la fecha: cualquier cifra de este capítulo se puede volver a obtener.
- Con todos los servicios encendidos, el VPS de 12 GB no se queda sin memoria (el 85 % llegaría con ≈ 1 842 estudiantes); el límite es la CPU. El análisis de voz cumple su meta hasta 5 estudiantes simultáneos, así que el umbral para escalar en horizontal es el worker de IA: un segundo nodo con más workers antes que más réplicas de la API.
- La alerta en vivo al docente cumple con amplio margen. La alerta de IA por voz bajó a 12,3 s tras corregir los hilos de faster-whisper, pero sigue por encima de los 10 s; la exactitud de los detectores (OE1) sigue sin medirse con datos etiquetados.
- Las pruebas exploratorias con agentes encontraron 24 defectos reales; hoy 22 corregidos, 2 mitigados, 0 sin corregir (de 24). La batería de seguridad, que los vuelve a comprobar, pasa 41 de 41 casos.

# Recomendaciones

- Escalar los workers de IA en un segundo nodo antes que la API, y bajar la transcripción por debajo de 10 s (modelo más liviano o proveedor externo) (Pierreluiggi y Héctor).
- Medir accuracy, FPR y P90 de la verificación facial con un protocolo de grabación con voluntarios para cerrar OE1 y OE4 (Jesús y Pierreluiggi).
- Encender el aviso de supervisión interrumpida (SUPERVISION_HEARTBEAT_REQUIRED) cuando todos los estudiantes tengan la app 1.2.0 (Héctor y Rider).
- Reducir el tiempo bloqueado al cargar la web (TBT) dividiendo el bundle, y cachear los recursos estáticos para la avalancha de ingresos (Rider).
- Prever el límite de ~200 conexiones en vivo del plan gratuito de Supabase para exámenes de más de 200 estudiantes: Supabase propio en el VPS o plan de pago.

# Referencias

Atoum, Y., Chen, L., Liu, A. X., Hsu, S. D. H., & Liu, X. (2017). Automated online exam proctoring. IEEE Transactions on Multimedia, 19(7), 1609–1624. https://doi.org/10.1109/TMM.2017.2656064

Google. (s. f.). Largest Contentful Paint (LCP). web.dev. https://web.dev/articles/lcp

Grafana Labs. (s. f.). k6 documentation. https://grafana.com/docs/k6/latest/

Locust. (s. f.). Locust documentation. https://docs.locust.io/

McCabe, T. J. (1976). A complexity measure. IEEE Transactions on Software Engineering, SE-2(4), 308–320. https://doi.org/10.1109/TSE.1976.233837

Miller, R. B. (1968). Response time in man-computer conversational transactions. Proceedings of the AFIPS Fall Joint Computer Conference, 33, 267–277.

Nielsen, J. (1993). Usability engineering. Academic Press.

Nielsen Norman Group. (1993/2014). Response times: The 3 important limits. https://www.nngroup.com/articles/response-times-3-important-limits/
