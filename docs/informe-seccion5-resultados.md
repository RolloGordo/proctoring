# Resultados

Todas las cifras de este capítulo salen de ejecuciones registradas en docs/evidence del repositorio. Las pruebas que escriben datos corrieron en un entorno aislado del VPS (Supabase local, réplicas de la API, Redis y workers de IA con la misma imagen de producción); las de humo, Lighthouse y el borde con k6, contra producción en modo de solo lectura. Cada batería dice qué cubre: si ejercita todos los servicios como un examen real (cámara, voz y transcripción incluidas) o solo una parte. Cada tabla termina con la fuente: el archivo de código que la produce y el archivo de evidencia del que sale cada número.

## Resultados por batería

**Tabla 1.** *Resultados por batería: qué cubre, el código que los produce y su evidencia*

| ID | Tipo | Qué cubre | Resultado | Código | Evidencia | Commit |
|---|---|---|---|---|---|---|
| UNIT-API | Unitarias | Código de la API aislado, con adaptadores en memoria; sin red ni servicios externos. | 1182/1182 pasan (7 omitidas) | services/api/tests/unit<br>services/api/tests/integration | tests/unitarias/corridas/UNIT-API/ | 58e0379 |
| UNIT-AI | Unitarias | Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos. | 229/229 pasan (6 omitidas) | services/ai/tests | tests/unitarias/corridas/UNIT-AI/ | b5bf2db |
| UNIT-WEB | Unitarias | Lógica y componentes de la web aislados (vitest); sin navegador real ni API. | 390/390 pasan | apps/web/src | tests/unitarias/corridas/UNIT-WEB/ | 58e0379 |
| UNIT-DESKTOP | Unitarias | Proceso principal de la app de escritorio aislado (vitest); sin Electron ni API. | 65/65 pasan | apps/desktop/src | tests/unitarias/corridas/UNIT-DESKTOP/ | 58e0379 |
| UNIT-AUTOSCALER | Unitarias | El autoescalador aislado, con Docker simulado. | 7/7 pasan | deploy/autoescalado/test_autoescalador.py | tests/unitarias/corridas/UNIT-AUTOSCALER/ | bd1aedb |
| WHITE-BOX | Caja blanca | Las reglas críticas del dominio y el limitador de peticiones, aisladas, con cobertura de ramas. | 83/83 pasan | tests/caja_blanca/test_caja_blanca.py | tests/caja_blanca/corridas/WHITE-BOX/ | bd1aedb |
| BLACK-BOX | Caja negra | Solo la API por HTTP contra el entorno aislado; sin web, cámara ni audio. | 105/105 pasan | tests/caja_negra/test_caja_negra.py | tests/caja_negra/corridas/BLACK-BOX/ | 5147e95 |
| FUNCTIONAL | Funcionales | La API por HTTP contra el entorno aislado, un requisito por caso; sin cámara ni audio reales. | 28/28 pasan | tests/funcional/test_funcional.py | tests/funcional/corridas/FUNCTIONAL/ | 5147e95 |
| INTEGRATION | Integración | Todos los servicios reales del entorno aislado: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA (transcripción, similitud y rostro) y Realtime; un estudiante a la vez. | 18/18 pasan | tests/integracion/test_integracion.py | tests/integracion/corridas/INTEGRATION/ | 543fad1 |
| SECURITY | Seguridad | La API, PostgREST y Auth del entorno aislado, con tokens reales y falsos; sin web. | 41/41 pasan | tests/seguridad/test_seguridad.py | tests/seguridad/corridas/SECURITY/ | 5147e95 |
| E2E-WEB | Extremo a extremo | La web en Chromium real (docente y estudiante) contra el entorno aislado; sin la app de escritorio ni cámara física. | 15/15 pasan | tests/e2e/test_e2e_web.py | tests/e2e/corridas/E2E-WEB/ | 5147e95 |
| SMOKE-PROD | Humo | Producción, solo lectura: la web, `/health` de la API, cabeceras y CORS. | 33/33 pasan | tests/humo/test_humo.py | tests/humo/corridas/SMOKE-PROD/ | bd1aedb |
| STRESS-STEPS | Estrés | Un examen real con todos los servicios a la vez: HTTP de la API, verificación de rostro, capturas a Storage y voz con transcripción y similitud en el worker de IA. | corrida completa | tests/carga/escalones.py<br>tests/carga/locustfile.py<br>tests/carga/completa/ia_audio.py | tests/carga/corridas/STRESS-STEPS/ | 543fad1 |
| AVAILABILITY | Disponibilidad | Réplicas de la API y Redis del entorno aislado (caídas provocadas) y el historial de producción. | corrida completa | tests/carga/disponibilidad.py | tests/carga/corridas/AVAILABILITY/ | 8d19000 |
| LOAD | Carga | Solo la API por HTTP, como la usa un examen real: ingreso con código, sala de espera, preguntas, respuestas, señales JSON y entrega, más el docente refrescando la sala y las alertas. **No** incluye cámara, audio, transcripción ni Realtime: los 1.020 estudiantes no son «con todo encendido». Eso lo miden STRESS-STEPS (todos los servicios) y AI-VOICE-QUEUE (la voz). | medición completa (metas en summary.md) | ver summary.md | tests/carga/corridas/LOAD/ | 2d424f5 |
| LOAD-FULL | Carga y resistencia | La API por HTTP como la usa un examen real (ingreso con código, sala de espera, preguntas, respuestas, señales JSON de todos los módulos y entrega) y el docente refrescando la sala y las alertas. **No** incluye cámara, audio ni transcripción: eso lo miden STRESS-STEPS y AI-VOICE-QUEUE. | medición completa (metas en informe.html) | tests/carga/locustfile.py, tests/carga/recursos.py, tests/carga/completa/informe_completo.py | tests/carga/corridas/LOAD-FULL/ | c5861ba |
| K6-STRESS | Estrés y concurrencia | La API por HTTP: ingreso, señales de supervisión y lectura del docente. Sin cámara, audio ni web. | medición completa | tests/carga/k6/estres.js, tests/carga/completa/sembrar.py | tests/carga/corridas/K6-STRESS/ | c5861ba |
| K6-EDGE | Carga sobre producción (solo lectura) | Solo lectura de producción: la página con todos sus recursos, `/health` de la API, el preflight de CORS y las defensas (413, 404 de archivos sensibles, 401 con token falso, cabeceras). No crea cuentas ni datos y no entra al examen. | 40.668 peticiones, 0 errores; 2 de 5 umbrales de latencia no se cumplen | tests/carga/k6/borde.js | tests/carga/corridas/K6-EDGE/ | a1aebb1 |
| REALTIME | Concurrencia (tiempo real) | WebSocket de Supabase Realtime y la API: los estudiantes mandan señales por HTTP y el docente las recibe en vivo. Sin cámara ni audio: las señales son las que mandaría el cliente. | medición completa (meta: alerta al docente < 5 s) | tests/carga/completa/tiempo_real.py | tests/carga/corridas/REALTIME/ | c5861ba |
| BROWSERS | Extremo a extremo bajo carga | La web real del examen en Chromium con la supervisión encendida: cámara (video de prueba de Chromium), micrófono (un WAV), detectores de MediaPipe en el navegador, envío de señales y la vista en vivo del docente. Sin la app de escritorio. | medición completa; defecto encontrado (corregido en #120) | tests/carga/video/carga_video.py | tests/carga/corridas/BROWSERS/ | c5861ba |
| AI-VOICE-QUEUE | Rendimiento del servicio de IA | El camino completo de la voz: subida del audio a Storage, evento `speech_detected` por la API, cola en Redis, worker de IA real (transcripción faster-whisper small + similitud con el enunciado) y el análisis guardado en la base. Sin cámara. | medición completa (meta: alerta de IA por voz < 10 s; no se cumple) | tests/carga/completa/ia_audio.py, services/ai/tasks.py, services/ai/audio_runtime.py | tests/ia/corridas/AI-VOICE-QUEUE/ | c5861ba |
| AI-MODELS | Rendimiento de los modelos de IA | Los modelos de IA aislados del resto del sistema: carga, memoria, latencia y fidelidad del codificador de similitud, y el worker real de la cola bajo distintos límites de CPU y memoria. No pasa por la API ni por la web. | medición completa | services/ai/spikes/ (export_onnx_minilm, measure_queue_worker.py, stage0_docker_limits.py) | tests/ia/corridas/AI-MODELS/ | b2dd8de |
| LIGHTHOUSE | Rendimiento y accesibilidad de la web | La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen ni a las pantallas con sesión. | medición completa | tests/web/lighthouse.sh | tests/web/corridas/LIGHTHOUSE/ | a1aebb1 |
| CODE-QUALITY | Calidad del código | El código de la API: toda su suite de pruebas para la cobertura del dominio y el análisis estático para la complejidad. | medición completa | tests/calidad/metricas_codigo.py | tests/calidad/corridas/CODE-QUALITY/ | f1e45a3 |
| EXPLORATORY-AGENTS | Exploratorias con agentes de IA | La web, la API y PostgREST del entorno aislado, usados por tres agentes como los usaría una persona (Chrome real y peticiones directas); sin la app de escritorio. | 22 corregidos, 2 mitigados, 0 sin corregir (de 24) | ver summary.md | tests/exploratorias/corridas/EXPLORATORY-AGENTS/ | 2d424f5 |

Cada fila se repite con «python tests/evidencia.py <ID> --corridas N» desde la raíz del repositorio. Cada prueba guarda todas sus corridas en tests/<tipo>/corridas/<ID>/corrida-NN, con la salida completa de la herramienta (output.txt), los casos (junit.xml y results.json), qué se corrió y con qué commit (run.json) y su resumen (summary.md); el README de la prueba resume todas las corridas, cuáles valen y por qué. Las cifras de este capítulo salen de la última corrida válida. El índice está en docs/evidence/README.md.

## Métricas de calidad del software

**Tabla 2.** *Métricas de calidad del software*

| Métrica | Valor | Meta | Evaluación |
|---|---|---|---|
| Pruebas unitarias que pasan (API, IA, web, escritorio, autoescalador) | 1 873 | Todas | Cumple |
| Cobertura de líneas del dominio de la API | 96,4 % | ≥ 80 % | Cumple |
| Ramas del dominio cubiertas | 331 de 358 | — | — |
| Complejidad ciclomática media de la API (McCabe) | 2,78 en 820 funciones | ≤ 5 (rango A) | Cumple |
| Puntaje de mutación del dominio (27/11) | 97,9 % (229/234) | ≥ 90 % | Cumple |
| Comprobaciones de humo en producción | 33 de 33 | Todas | Cumple |

Fuente: código tests/calidad/metricas_codigo.py y tests/evidencia.py; evidencia tests/calidad/corridas/CODE-QUALITY/corrida-01/ (coverage-domain.json, radon-cc.json, mutmut.json), tests/unitarias/corridas/UNIT-*/ (última corrida válida, run.json) y tests/humo/corridas/SMOKE-PROD/corrida-01/run.json.

## Estrés escalonado con todos los servicios

Se aumentó la carga por escalones de 1, 5, 10, 30, 50, 100, 300 estudiantes simultáneos, 3,0 minutos cada uno, con todos los servicios activos: la API (ingreso, preguntas, respuestas, eventos y entrega simulados con Locust), la verificación facial con un rostro real (InsightFace en el worker de IA), una captura de cámara cada 30 s subida a Storage, y un fragmento de voz por estudiante transcrito con faster-whisper y comparado con el enunciado. Se registró la CPU y la memoria del VPS (6 vCPU, 12 GB) y de cada contenedor.

**Tabla 3.** *Resultados por escalón de estudiantes simultáneos*

| Estudiantes | Peticiones | Errores | p95 HTTP (ms) | Rostro P90 (ms) | Voz p95 (s) | Voz analizados | CPU máx | RAM máx (MiB) | kbps/estud. |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 375 | 0,00 % | 650 | 549 | 9,4 | 1/1 | 53,4 % | 4 914 | 64,5 |
| 5 | 593 | 0,00 % | 1 700 | 2 186 | 9,7 | 5/5 | 63,1 % | 5 259 | 59,1 |
| 10 | 815 | 0,00 % | 2 400 | 926 | 16,3 | 10/10 | 86,7 % | 5 327 | 56,5 |
| 30 | 1 824 | 0,00 % | 2 900 | 1 639 | 64,9 | 30/30 | 97,7 % | 5 797 | 45,4 |
| 50 | 2 573 | 0,00 % | 3 600 | 1 445 | 153,0 | 50/50 | 95,6 % | 5 843 | 21,8 |
| 100 | 3 575 | 0,00 % | 6 000 | 1 616 | 293,3 | 100/100 | 97,4 % | 5 874 | 7,2 |
| 300 | 5 694 | 0,65 % | 8 800 | 1 407 | 810,4 | 183/300 | 96,8 % | 6 016 | 2,1 |

Fuente: código tests/carga/escalones.py (con tests/carga/locustfile.py y tests/carga/recursos.py); evidencia tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json, report.md y step-N_stats.csv, step-N-host.csv, step-N-resources.csv por escalón.

**Figura 1.** *Latencia de la API y uso de CPU y memoria del VPS según los estudiantes simultáneos*

![Latencia de la API y uso de CPU y memoria del VPS según los estudiantes simultáneos](../tests/carga/corridas/STRESS-STEPS/corrida-01/g-escalones.png)

*Nota.* Fuente: Elaboración propia con tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json.

**Tabla 4.** *Capacidad del VPS y umbral para escalar en horizontal*

| Dimensión | Resultado |
|---|---|
| Memoria | 5 392 MiB de base + 2,59 MiB por estudiante; 85 % de la RAM ≈ 1 842 estudiantes |
| CPU | 78,3 % de base + 0,086 % por estudiante; 80 % de la CPU ≈ 20 estudiantes |
| API: p95 ≤ 500 ms | cumple hasta 0; incumple desde 1 |
| API: errores ≤ 1 % | cumple hasta 300; incumple desde ninguno (no se alcanzó) |
| Verificación facial: P90 ≤ 500 ms | cumple hasta 0; incumple desde 1 |
| Voz: p95 evento→análisis ≤ 10 s | cumple hasta 5; incumple desde 10 |

Fuente: código tests/carga/escalones.py, función capacidad(); evidencia tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json (clave «capacidad»).

Lectura: la API no tuvo ningún error hasta 100 estudiantes simultáneos y con 300 la tasa fue de 0,65 %, pero su p95 creció de 650 ms a 8 800 ms. En el escalón más alto, lo que más CPU usa es «worker IA» (514 % de un núcleo) y luego «api (réplicas)» (314 %). La memoria no limita: la recta llega al 85 % recién con ≈ 1 842 estudiantes. El límite es la CPU del único VPS, que comparten la IA, la API, la base de prueba y producción: el análisis de voz cumple su meta hasta 5 estudiantes y desde 10 la cola de audio crece con cada estudiante. Por eso el umbral para escalar en horizontal lo marca el worker de IA: más workers en un segundo nodo, antes que más réplicas de la API.

## Carga: el examen completo con muchos estudiantes

Estas corridas usan solo la API por HTTP, como la usa un examen real (ingreso, sala, preguntas, respuestas, señales y entrega). No incluyen cámara, audio ni transcripción; esos servicios están en el estrés escalonado y en la cola de IA. Se separan para que ninguna cifra de miles de estudiantes se lea como «con todo encendido».

**Tabla 5.** *Examen completo por HTTP con Locust*

| Escenario | Peticiones | Fallos | Mediana (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|---|---|
| Examen completo, 60 (18/11) | 1 853 | 0 (0,00 %) | 120 | 910 | 2 800 |
| Examen completo, 300 (18/11) | 8 500 | 0 (0,00 %) | 280 | 7 300 | 11 000 |
| Examen completo, 540 (18/11) | 12 200 | 1 (0,01 %) | 4 700 | 12 000 | 18 000 |
| Todos los módulos, 60 (18/11) | 6 438 | 0 (0,00 %) | 280 | 4 700 | 7 900 |
| Todos los módulos, 300 (18/11) | 21 899 | 0 (0,00 %) | 2 300 | 15 000 | 20 000 |
| 120 durante 20 min (18/11) | 13 830 | 0 (0,00 %) | 210 | 2 600 | 5 100 |
| Examen completo, 60 (02/12) | 1 895 | 0 (0,00 %) | 110 | 280 | 650 |
| Examen completo, 300 (02/12) | 9 498 | 0 (0,00 %) | 130 | 490 | 1 100 |
| Examen completo, 1.020 (02/12) | 25 257 | 4 (0,02 %) | 3 400 | 8 700 | 10 000 |

Fuente: código tests/carga/locustfile.py y tests/carga/recursos.py; evidencia tests/carga/corridas/LOAD-FULL/corrida-01/ y tests/carga/corridas/LOAD/corrida-01/, fila «Aggregated» de cada *_stats.csv; uso de CPU y memoria en *-recursos.csv.

Con k6 se lanzaron 600 ingresos en el mismo segundo: p95 de 13 965 ms (umbral p(95)<3000: no se cumple). Las reglas de los cinco niveles de supervisión se cumplieron en el 100,00 % de las señales y la severidad fue la esperada en el 100,00 %.

Fuente: código tests/carga/k6/estres.js; evidencia tests/carga/corridas/K6-STRESS/corrida-01/k6-estres.json.

## Concurrencia: alertas en vivo

**Tabla 6.** *Alertas al docente por Supabase Realtime con estudiantes haciendo trampa a la vez*

| Estudiantes | Canales suscritos | Señales vistas | Alertas perdidas | p50 (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|---|---|---|
| 300 | 225 de 305 | 2874 de 2874 | 1 de 2458 | 639 | 3 052 | 4 724 |
| 600 | 227 de 610 | 1233 de 1233 | 0 de 1048 | 488 | 1 513 | 3 623 |

Fuente: código tests/carga/completa/tiempo_real.py; evidencia tests/carga/corridas/REALTIME/corrida-01/realtime-300.json y realtime-600.json.

Los canales que no llegan a suscribirse son el límite de conexiones simultáneas del plan gratuito de Supabase (unas 200); quien queda fuera sigue registrando sus señales, pero el docente no las ve en vivo sino al recargar.

## Servicio de IA por voz

**Tabla 7.** *Cola de IA por voz con worker real (faster-whisper small), 18/11*

| Audios a la vez | Analizados | Proceso p50 (s) | Cola p95 (s) | Total p95 (s) | Bajo 10 s | Último (s) |
|---|---|---|---|---|---|---|
| 1 | 1/1 | 36,4 | 0,4 | 36,8 | 0/1 | 37,7 |
| 1 | 1/1 | 23,5 | 0,4 | 23,9 | 0/1 | 25,1 |
| 1 | 1/1 | 18,8 | 1,3 | 20,1 | 0/1 | 20,8 |
| 5 | 5/5 | 22,6 | 40,9 | 64,2 | 0/5 | 65,2 |
| 10 | 10/10 | 22,7 | 96,5 | 122,2 | 0/10 | 124,3 |
| 30 | 30/30 | 25,0 | 342,1 | 376,7 | 0/30 | 405,9 |

Fuente: código tests/carga/completa/ia_audio.py; services/ai/tasks.py; evidencia tests/ia/corridas/AI-VOICE-QUEUE/corrida-01/ia.json.

El 18/11 un solo audio tardaba entre 20,1 y 36,8 s. Tras fijar los hilos de faster-whisper al límite de CPU del contenedor (commit 4d9852e), el estrés del 11/12 midió 9,4 s de p95 con un estudiante. Con varios audios a la vez el tiempo de proceso casi no cambia, pero la espera en la cola crece con cada audio: se escala con más workers, no con una CPU más rápida.

**Tabla 8.** *Codificador de similitud: PyTorch frente a ONNX*

| Variante | Disco (MiB) | RSS (MiB) | Carga (s) | Primera similitud (ms) | Coseno vs PyTorch |
|---|---|---|---|---|---|
| PyTorch FP32 (línea base) | 448,8 | 1 094 | 5,20 | 18,6 | 1,0000 |
| ONNX FP32 completo | 448,5 | 864 | 2,01 | 17,6 | 1,0000 |
| ONNX INT8 completo | 112,7 | 486 | 0,82 | 8,9 | 0,9887 |
| ONNX INT8 es_en (producción) | 54,2 | 221 | 0,36 | 8,8 | 0,9887 |

Fuente: código services/ai/spikes (exportación ONNX y medición de memoria); evidencia tests/ia/corridas/AI-MODELS/corrida-01/onnx-minilm-experiment.json (export_and_quantization, host_isolated_subprocess_memory, embedding_parity).

## Ancho de banda

**Tabla 9.** *Tráfico medido por escalón*

| Estudiantes | Respuestas HTTP (MB) | Subidas a Storage (MB) | Mbps medios | kbps por estudiante |
|---|---|---|---|---|
| 1 | 0,98 | 0,49 | 0,065 | 64,5 |
| 5 | 4,24 | 2,46 | 0,296 | 59,1 |
| 10 | 7,88 | 4,92 | 0,565 | 56,5 |
| 30 | 19,80 | 14,75 | 1,363 | 45,4 |
| 50 | 25,47 | 22,28 | 1,091 | 21,8 |
| 100 | 22,59 | 34,72 | 0,723 | 7,2 |
| 300 | 11,83 | 85,64 | 0,643 | 2,1 |

Fuente: código tests/carga/escalones.py, función medir(); evidencia tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json (clave «ancho_de_banda»).

Como no se envía video continuo (solo eventos, capturas cada 30 s y fragmentos de voz con habla), cada estudiante consume unos 62 kbps (media de los escalones con la CPU por debajo del 80 %: 1, 5 estudiantes). Cien estudiantes suman ≈ 6,2 Mbps entre bajada y subida. En los escalones saturados la cifra por estudiante baja, pero no porque necesiten menos: la API responde más lento y cada estudiante alcanza a hacer menos peticiones en el mismo tiempo.

## Disponibilidad: MTTR y MTBF

Se provocaron caídas reales: el proceso del contenedor se mata con SIGKILL desde el host (no con «docker kill», que la política de reinicio no trata como falla) mientras un sondeo pide la salud de la API cada 100 ms. El tiempo de recuperación va desde la caída hasta la primera respuesta correcta.

**Tabla 10.** *Tiempo medio de recuperación (MTTR) por escenario de falla*

| Escenario | Repeticiones | MTTR | Peor | Peticiones fallidas (media) | Corte visible (media) |
|---|---|---|---|---|---|
| Se cae una réplica de la API | 3 | 1,70 s | 2,35 s | 0,7 | 0,07 s |
| Se caen todas las réplicas de la API | 3 | 13,45 s | 13,95 s | 106,3 | 12,61 s |
| Se cae Redis (cola) | 3 | 0,92 s | 1,04 s | 0,0 | 0,00 s |

Fuente: código tests/carga/disponibilidad.py; evidencia tests/carga/corridas/AVAILABILITY/corrida-01/metrics.json y probe-<escenario>-<n>.csv.

**Tabla 11.** *Tiempo medio entre fallas (MTBF) observado en producción*

| Servicio | Horas observadas | Fallas | MTBF |
|---|---|---|---|
| ai-worker-rrcohr | 709 | 1 | 709 h |
| api-m4kgbc | 709 | 0 | > 709 h (sin fallas) |
| redis-60aco2 | 709 | 0 | > 709 h (sin fallas) |
| web-5gzl1w | 618 | 0 | > 618 h (sin fallas) |

Fuente: código tests/carga/disponibilidad.py (historial de tareas de Docker Swarm en producción, solo lectura); evidencia tests/carga/corridas/AVAILABILITY/corrida-01/metrics.json (clave «mtbf»).

Con A = MTBF / (MTBF + MTTR), tomando como MTBF de la API al menos las 709 h observadas sin fallas y como MTTR el de una réplica, la disponibilidad estimada es de al menos 99,9999 %. Si se cayeran todas las réplicas a la vez, el corte visible medido es de unos 13 s; por eso producción corre con dos réplicas o más.

## Seguridad

**Tabla 12.** *Casos de seguridad y resultado*

| ID | Técnica | Qué se comprueba | Pasan |
|---|---|---|---|
| SEC-01 | Control de acceso (OWASP A01) | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía crear su propio examen y registrar decisiones falsas (AS-H01). | 7/7 |
| SEC-02 | Escalada de privilegios | Un estudiante no puede ponerse rol docente editando su perfil por PostgREST. | 1/1 |
| SEC-03 | Exposición de datos (OWASP A01) | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión (AT-34). | 8/8 |
| SEC-04 | Exposición de datos | Con solo la clave pública (sin iniciar sesión) no se lee ninguna tabla. | 4/4 |
| SEC-05 | Aislamiento entre estudiantes | Lo que se le concede leer (eventos, para Realtime) lo filtra RLS: un estudiante no ve los eventos de otro. | 1/1 |
| SEC-06 | Control de acceso | Matricularse con solo el id del examen (sin su código) se rechaza; con el código, entra (AT-09). | 1/1 |
| SEC-07 | Control de acceso | La URL firmada para subir evidencia solo se da a quien está matriculado en ese examen (AS-H03). | 1/1 |
| SEC-08 | Autenticación (OWASP A07) | Un token con firma inventada, aunque lleve el id de un usuario real, recibe 401. | 1/1 |
| SEC-09 | Denegación de servicio dirigida | Tokens falsos con el id de la víctima no agotan su límite de peticiones: se cuentan por IP, no por el `sub` sin verificar (AS-H07). | 1/1 |
| SEC-10 | Control de acceso por rol | Un estudiante no lista participantes, ni crea exámenes, ni registra decisiones. | 1/1 |
| SEC-11 | Exposición de datos | Las preguntas que recibe el estudiante no llevan la respuesta correcta en ninguna forma. | 1/1 |
| SEC-12 | Validación de entradas (OWASP A03) | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. | 8/8 |
| SEC-13 | Registro | Una cuenta nueva queda con el rol pedido (docente o estudiante), un correo repetido da 409, y el registro no devuelve tokens ni contraseñas. | 1/1 |
| SEC-14 | Inyección (OWASP A03) | Un título con SQL, HTML o plantillas se guarda como texto literal: ni error 500 ni interpretación. | 3/3 |
| SEC-15 | Validación de entradas | No se crea un examen que empieza en el pasado, ni con duración o tolerancia fuera de rango. | 1/1 |
| SEC-16 | Abuso automatizado | El registro público admite como mucho 20 intentos por minuto desde una misma IP; después responde 429 con Retry-After. | 1/1 |

Fuente: código tests/seguridad/test_seguridad.py; evidencia tests/seguridad/corridas/SECURITY/corrida-01/results.json, junit.xml y output.txt.

## La web vista por el usuario

**Tabla 13.** *Lighthouse sobre producción (11/12)*

| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | LCP | TBT | CLS |
|---|---|---|---|---|---|---|---|---|
| login | desktop | 83 | 100 | 100 | 58 | 0.7 s | 350 ms | 0.04 |
| login | mobile | 74 | 100 | 100 | 54 | 3.0 s | 650 ms | 0.013 |
| portada | desktop | 76 | 100 | 100 | 58 | 0.7 s | 420 ms | 0 |
| portada | mobile | 63 | 100 | 100 | 58 | 3.5 s | 890 ms | 0 |
| privacidad | desktop | 99 | 100 | 100 | 54 | 0.7 s | 0 ms | 0 |
| privacidad | mobile | 91 | 100 | 100 | 54 | 3.0 s | 40 ms | 0 |
| registro | desktop | 77 | 100 | 100 | 58 | 0.7 s | 510 ms | 0.039 |
| registro | mobile | 66 | 100 | 100 | 54 | 3.0 s | 1,180 ms | 0.013 |

Fuente: código tests/web/lighthouse.sh; evidencia tests/web/corridas/LIGHTHOUSE/corrida-01/lh-<página>-<dispositivo>.json.

La accesibilidad y las buenas prácticas están al 100 % en todas las páginas. El SEO bajo es a propósito: la web responde con «X-Robots-Tag: noindex» porque una plataforma de exámenes no debe aparecer en buscadores. El rendimiento en móvil baja por el tiempo bloqueado al cargar la aplicación (TBT).

**Tabla 14.** *El borde de producción con 250 visitantes y 60 peticiones/s a la API (k6, 11/12)*

| Qué | Mediana (ms) | p95 (ms) | p99 (ms) | Umbral | Evaluación |
|---|---|---|---|---|---|
| Cada petición de los visitantes | 935 | 3 320 | 5 081 | p(95)<1000 | No cumple |
| Página completa con sus recursos | 2 446 | 6 548 | 8 689 | p(95)<3000 | No cumple |
| API (/health y CORS) | 28 | 186 | 423 | p(95)<500 | Cumple |

Fuente: código tests/carga/k6/borde.js; evidencia tests/carga/corridas/K6-EDGE/corrida-01/k6-borde.json.

No hubo errores en 40 668 peticiones y las 348 comprobaciones de seguridad bajo carga se cumplieron (413, 404 de archivos sensibles, 401 con token falso y cabeceras). La API responde holgada; lo que no cumple es la descarga de la web por 250 navegadores sin caché a la vez, que satura la salida del VPS.

Con 8 navegadores Chromium reales rindiendo con cámara y micrófono de prueba, el envío de señales tuvo un p95 de 328 ms sin errores y la vista del docente se mantuvo en 2,1 cuadros por segundo. Esa corrida encontró que el rostro ausente se informaba siempre con 3 s y no llegaba a alerta; se corrigió en el PR #120.

Fuente: código tests/carga/video/carga_video.py; evidencia tests/carga/corridas/BROWSERS/corrida-01/navegadores.json.

# Discusión de resultados frente a los objetivos SMART

**Tabla 15.** *Objetivos medibles: resultado, evidencia y evaluación*

| Objetivo | Resultado obtenido | Evidencia | Evaluación |
|---|---|---|---|
| OE1 · Accuracy ≥ 80 % y FPR < 20 % por módulo | No medido con datos etiquetados: las baterías comprueban que cada detector emite su señal con la severidad correcta, no su exactitud frente a casos reales. | — | Pendiente |
| OE2 · Alerta de navegador o cámara al docente < 5 s | 0,15 s desde el evento hasta la fila en la pantalla del docente (Realtime) | tests/integracion/corridas/INTEGRATION/corrida-01/results.json, caso IN-14 | Cumple |
| OE3 · Alerta de IA por voz < 10 s | 12,3 s en integración sin carga; p95 de 9,4 s con 1 estudiante en el estrés | tests/integracion/corridas/INTEGRATION/corrida-01/results.json (IN-11); tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json | No cumple |
| OE4 · Verificación facial P90 < 500 ms | P90 de 549 ms del modelo con 1 estudiante, rostro real | tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json, clave «rostro» | No cumple |
| Disponibilidad | MTTR de una réplica 1,70 s; sin fallas de la API en 709 h | tests/carga/corridas/AVAILABILITY/corrida-01/metrics.json | Cumple |

OE2 se cumple con amplio margen porque Supabase Realtime empuja la fila nueva de alerts por WebSocket sin que la web consulte. OE3 y OE4 dependen del worker de IA en CPU: la transcripción con Whisper small y el modelo de rostro corren en 2 vCPU por worker. Durante estas pruebas se encontró que faster-whisper usaba siempre 4 hilos en contenedores limitados a 2 CPU, y que esa competencia elevaba la transcripción de un fragmento de 5 s de ~9 s a ~14 s (services/ai/audio_runtime.py, función asr_local_threads, commit 4d9852e). La corrección acerca la voz a la meta, pero con más estudiantes la cola de audio crece linealmente: el número de workers de IA, y no la API, es lo primero que hay que escalar.

OE1 no se puede dar por cumplido ni por incumplido: medir accuracy y FPR exige grabaciones reales y etiquetadas de personas que miran fuera, se ausentan, hablan o consultan un asistente. Se propone un protocolo de grabación con voluntarios para cerrarlo.

## Comparación con otros trabajos y estándares

**Tabla 16.** *Comparación de los resultados con otros trabajos y estándares*

| Aspecto | Referencia | Este proyecto | Lectura |
|---|---|---|---|
| Tiempo de respuesta percibido | Nielsen (1993): 1 s mantiene el flujo; 10 s es el límite de la atención | Alerta al docente en 0,15 s; análisis de voz en 12,3 s | La alerta está muy por debajo de 1 s; el análisis de voz todavía supera los 10 s |
| Carga de la web | web.dev: LCP ≤ 2,5 s es «bueno» | LCP de la portada: 0.7 s en escritorio y 3.5 s en móvil simulado (4G lenta) | Bueno en escritorio; en móvil lento queda por encima |
| Supervisión con hardware | Atoum et al. (2017): cámara frontal, cámara vestible y micrófono, 24 sujetos | Solo la cámara del equipo y el micrófono; detección en el cliente | Menor costo de adopción; falta medir la exactitud con datos propios |
| Decisión humana | Atoum et al. (2017) clasifica automáticamente el comportamiento como trampa | El sistema calcula un riesgo desglosado por señal y nunca decide: la decisión es del docente, con justificación | Alineado con un enfoque de auditor y no de juez |

Fuente: código las baterías citadas en este capítulo; evidencia tests/integracion/corridas/INTEGRATION/corrida-01/results.json (IN-11, IN-14) y tests/web/corridas/LIGHTHOUSE/corrida-01/.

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
