# Resultados

Según las ejecuciones de las pruebas realizadas, registradas en el repositorio (https://github.com/RolloGordo/proctoring/tree/main/tests: cada prueba con sus corridas y los logs de cada una en tests/<tipo>/corridas/), se obtuvieron los resultados de este capítulo. El código de las pruebas no se reproduce aquí: cada tabla lo cita junto con el archivo de la corrida del que sale cada número. Las pruebas que escriben datos corrieron en un entorno aislado del VPS (Supabase local, réplicas de la API, Redis y workers de IA con la misma imagen de producción); las de humo, Lighthouse y el borde con k6, contra producción en modo de solo lectura. Cada batería dice qué cubre: si ejercita todos los servicios como un examen real (cámara, voz y transcripción incluidas) o solo una parte.

## Pruebas ejecutadas y sus corridas

**Tabla 1.** *Pruebas ejecutadas: qué cubren, cuántas corridas, resultado consolidado, código y evidencia*

| ID | Tipo | Qué cubre | Corridas | Resultado consolidado | Código | Evidencia |
|---|---|---|---|---|---|---|
| UNIT-API | Unitarias | Código de la API aislado, con adaptadores en memoria; sin red ni servicios externos. | 3 (3 válidas) | 1200 de 1200 casos sin fallar en ninguna corrida | services/api/tests/unit<br>services/api/tests/integration | tests/unitarias/corridas/UNIT-API/ |
| UNIT-AI | Unitarias | Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos. | 3 (3 válidas) | 229 de 229 casos sin fallar en ninguna corrida | services/ai/tests | tests/unitarias/corridas/UNIT-AI/ |
| UNIT-WEB | Unitarias | Lógica y componentes de la web aislados (vitest); sin navegador real ni API. | 3 (3 válidas) | 390 de 390 casos sin fallar en ninguna corrida | apps/web/src | tests/unitarias/corridas/UNIT-WEB/ |
| UNIT-DESKTOP | Unitarias | Proceso principal de la app de escritorio aislado (vitest); sin Electron ni API. | 3 (3 válidas) | 65 de 65 casos sin fallar en ninguna corrida | apps/desktop/src | tests/unitarias/corridas/UNIT-DESKTOP/ |
| UNIT-AUTOSCALER | Unitarias | El autoescalador aislado, con Docker simulado. | 3 (3 válidas) | 7 de 7 casos sin fallar en ninguna corrida | deploy/autoescalado/test_autoescalador.py | tests/unitarias/corridas/UNIT-AUTOSCALER/ |
| WHITE-BOX | Caja blanca | Las reglas críticas del dominio y el limitador de peticiones, aisladas, con cobertura de ramas. | 3 (3 válidas) | 83 de 83 casos sin fallar en ninguna corrida | tests/caja_blanca/test_caja_blanca.py | tests/caja_blanca/corridas/WHITE-BOX/ |
| BLACK-BOX | Caja negra | Solo la API por HTTP contra el entorno aislado; sin web, cámara ni audio. | 5 (3 válidas) | 105 de 105 casos sin fallar en ninguna corrida | tests/caja_negra/test_caja_negra.py | tests/caja_negra/corridas/BLACK-BOX/ |
| BLACK-BOX-WEB | Caja negra | La web real en Chromium (formularios de registro, examen, ajustes y curso) contra una API en memoria; sin base de datos, cámara ni audio. | 3 (3 válidas) | 25 de 25 casos sin fallar en ninguna corrida | tests/caja_negra/test_caja_negra_web.py | tests/caja_negra/corridas/BLACK-BOX-WEB/ |
| FUNCTIONAL | Funcionales | La API por HTTP contra el entorno aislado, un requisito por caso; sin cámara ni audio reales. | 3 (3 válidas) | 28 de 28 casos sin fallar en ninguna corrida | tests/funcional/test_funcional.py | tests/funcional/corridas/FUNCTIONAL/ |
| INTEGRATION | Integración | Todos los servicios reales del entorno aislado: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA (transcripción, similitud y rostro) y Realtime; un estudiante a la vez. | 3 (3 válidas) | 18 de 18 casos sin fallar en ninguna corrida | tests/integracion/test_integracion.py | tests/integracion/corridas/INTEGRATION/ |
| SECURITY | Seguridad | La API, PostgREST y Auth del entorno aislado, con tokens reales y falsos; sin web. | 6 (4 válidas) | 41 de 41 casos sin fallar en ninguna corrida | tests/seguridad/test_seguridad.py | tests/seguridad/corridas/SECURITY/ |
| E2E-WEB | Extremo a extremo | La web en Chromium real (docente y estudiante) contra el entorno aislado; sin la app de escritorio ni cámara física. | 7 (3 válidas) | 15 de 15 casos sin fallar en ninguna corrida | tests/e2e/test_e2e_web.py | tests/e2e/corridas/E2E-WEB/ |
| SMOKE-PROD | Humo | Producción, solo lectura: la web, `/health` de la API, cabeceras y CORS. | 4 (4 válidas) | 28 de 32 casos sin fallar en ninguna corrida; 0 fallan siempre, 4 inestables | tests/humo/test_humo.py | tests/humo/corridas/SMOKE-PROD/ |
| STRESS-STEPS | Estrés | Un examen real con todos los servicios a la vez: HTTP de la API, verificación de rostro, capturas a Storage y voz con transcripción y similitud en el worker de IA. | 2 (2 válidas) | medición en cada corrida (ver su report.md) | tests/carga/escalones.py<br>tests/carga/locustfile.py<br>tests/carga/completa/ia_audio.py | tests/carga/corridas/STRESS-STEPS/ |
| BREAKPOINT | Estrés hasta la caída | Solo la API por HTTP (examen completo con Locust, sin cámara ni voz) con el autoescalador de producción sobre las réplicas del entorno aislado: cuántos estudiantes caben antes de que caiga. | 2 (1 válidas) | medición en cada corrida (ver su report.md) | tests/carga/quiebre.py<br>tests/carga/locustfile.py<br>deploy/autoescalado/autoescalador.py | tests/carga/corridas/BREAKPOINT/ |
| AVAILABILITY | Disponibilidad | Réplicas de la API y Redis del entorno aislado (caídas provocadas) y el historial de producción. | 2 (2 válidas) | medición en cada corrida (ver su report.md) | tests/carga/disponibilidad.py | tests/carga/corridas/AVAILABILITY/ |
| LIGHTHOUSE | Rendimiento de la web | La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen. | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/web/lighthouse.sh | tests/web/corridas/LIGHTHOUSE/ |
| K6-EDGE | Carga sobre producción (solo lectura) | Solo lectura de producción: la página con sus recursos, `/health`, CORS y las defensas (413, 404, 401, cabeceras). No crea datos ni entra al examen. | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/carga/k6/borde.js<br>tests/carga/k6/borde_remoto.sh | tests/carga/corridas/K6-EDGE/ |
| CODE-QUALITY | Calidad del código | El código de la API: toda su suite para la cobertura del dominio y el análisis estático para la complejidad. | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/calidad/metricas_codigo.py | tests/calidad/corridas/CODE-QUALITY/ |
| EFFICACY-IDENTITY | Eficacia de detección | El motor facial del worker (YuNet + SFace int8) con el umbral de la API, sobre fotos públicas. | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/eficacia/identidad.py<br>services/ai/vision/opencv_sface.py<br>services/api/src/proctoring_api/domain/identity.py | tests/eficacia/corridas/EFFICACY-IDENTITY/ |
| EFFICACY-DESKTOP | Eficacia de detección | El proceso principal de la app de escritorio: su detector de foco y su monitor de procesos. | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/eficacia/escritorio.py<br>tests/eficacia/escritorio/arnes.cjs<br>apps/desktop/src/main/index.ts<br>apps/desktop/src/main/processes.ts | tests/eficacia/corridas/EFFICACY-DESKTOP/ |
| EFFICACY-GAZE | Eficacia de detección | El modelo de rostro de la web y las reglas de vision-core.ts (giro de la cabeza y ojos). | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/eficacia/mirada.py<br>tests/eficacia/mirada/regla.ts<br>apps/web/src/supervision/detectores/vision-core.ts | tests/eficacia/corridas/EFFICACY-GAZE/ |
| EFFICACY-AI-VOICE | Eficacia de detección | La configuración de los workers de producción y su modelo de similitud con el enunciado. | 3 (3 válidas) | medición en cada corrida (ver su report.md) | tests/eficacia/voz.py<br>services/ai/audio_runtime.py<br>services/api/src/proctoring_api/domain/audio_analysis.py | tests/eficacia/corridas/EFFICACY-AI-VOICE/ |
| LOAD | Carga | Solo la API por HTTP, como la usa un examen real: ingreso con código, sala de espera, preguntas, respuestas, señales JSON y entrega, más el docente refrescando la sala y las alertas. **No** incluye cámara, audio, transcripción ni Realtime: los 1.020 estudiantes no son «con todo encendido». Eso lo miden STRESS-STEPS (todos los servicios) y AI-VOICE-QUEUE (la voz). | 1 (1 válidas) | medición completa (metas en summary.md) | ver summary.md | tests/carga/corridas/LOAD/ |
| LOAD-FULL | Carga y resistencia | La API por HTTP como la usa un examen real (ingreso con código, sala de espera, preguntas, respuestas, señales JSON de todos los módulos y entrega) y el docente refrescando la sala y las alertas. **No** incluye cámara, audio ni transcripción: eso lo miden STRESS-STEPS y AI-VOICE-QUEUE. | 1 (1 válidas) | medición completa (metas en informe.html) | tests/carga/locustfile.py, tests/carga/recursos.py, tests/carga/completa/informe_completo.py | tests/carga/corridas/LOAD-FULL/ |
| K6-STRESS | Estrés y concurrencia | La API por HTTP: ingreso, señales de supervisión y lectura del docente. Sin cámara, audio ni web. | 1 (1 válidas) | medición completa | tests/carga/k6/estres.js, tests/carga/completa/sembrar.py | tests/carga/corridas/K6-STRESS/ |
| REALTIME | Concurrencia (tiempo real) | WebSocket de Supabase Realtime y la API: los estudiantes mandan señales por HTTP y el docente las recibe en vivo. Sin cámara ni audio: las señales son las que mandaría el cliente. | 1 (1 válidas) | medición completa (meta: alerta al docente < 5 s) | tests/carga/completa/tiempo_real.py | tests/carga/corridas/REALTIME/ |
| BROWSERS | Extremo a extremo bajo carga | La web real del examen en Chromium con la supervisión encendida: cámara (video de prueba de Chromium), micrófono (un WAV), detectores de MediaPipe en el navegador, envío de señales y la vista en vivo del docente. Sin la app de escritorio. | 1 (1 válidas) | medición completa; defecto encontrado (corregido en #120) | tests/carga/video/carga_video.py | tests/carga/corridas/BROWSERS/ |
| AI-VOICE-QUEUE | Rendimiento del servicio de IA | El camino completo de la voz: subida del audio a Storage, evento `speech_detected` por la API, cola en Redis, worker de IA real (transcripción faster-whisper small + similitud con el enunciado) y el análisis guardado en la base. Sin cámara. | 1 (1 válidas) | medición completa (meta: alerta de IA por voz < 10 s; no se cumple) | tests/carga/completa/ia_audio.py, services/ai/tasks.py, services/ai/audio_runtime.py | tests/ia/corridas/AI-VOICE-QUEUE/ |
| AI-MODELS | Rendimiento de los modelos de IA | Los modelos de IA aislados del resto del sistema: carga, memoria, latencia y fidelidad del codificador de similitud, y el worker real de la cola bajo distintos límites de CPU y memoria. No pasa por la API ni por la web. | 1 (1 válidas) | medición completa | services/ai/spikes/ (export_onnx_minilm, measure_queue_worker.py, stage0_docker_limits.py) | tests/ia/corridas/AI-MODELS/ |
| EXPLORATORY-AGENTS | Exploratorias con agentes de IA | La web, la API y PostgREST del entorno aislado, usados por tres agentes como los usaría una persona (Chrome real y peticiones directas); sin la app de escritorio. | 1 (1 válidas) | 22 corregidos, 2 mitigados, 0 sin corregir (de 24) | ver summary.md | tests/exploratorias/corridas/EXPLORATORY-AGENTS/ |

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

Fuente: código tests/calidad/metricas_codigo.py y tests/evidencia.py; evidencia tests/calidad/corridas/CODE-QUALITY/corrida-03/ (coverage-domain.json, radon-cc.json, mutmut.json), tests/unitarias/corridas/UNIT-*/ (última corrida válida, run.json) y tests/humo/corridas/SMOKE-PROD/corrida-04/run.json.

## Eficacia de detección

Se midió cada módulo con datos cuya respuesta correcta se conoce, usando el mismo código y los mismos umbrales que producción: fotos públicas con identidad o pose de la cabeza etiquetadas, situaciones provocadas en la app de escritorio real y lecturas reales del enunciado ya transcritas. Ninguna prueba grabó a personas.

**Tabla 3.** *Eficacia por módulo frente a la meta (accuracy ≥ 80 % y FPR < 20 %)*

| Módulo | Datos | N | Accuracy | FPR | Sensibilidad | Meta | Observación |
|---|---|---|---|---|---|---|---|
| Identidad | LFW, 6 000 pares | 4 644 | 99,07 % | 1,82 % | 99,96 % | Cumple | Suplantación aceptada 0,04 %; 1 356 pares no concluyentes (fotos con más de una cara) |
| Foco de ventana | Ensayos provocados en la app | 64 | 100,00 % | 0,00 % | 100,00 % | Cumple | Error medio de la duración 17 ms |
| Procesos | Ejecutables con nombres reales y parecidos | 33 | 84,85 % | 0,00 % | 72,22 % | Cumple | No detecta: CiscoCollabHost.exe, TeamViewer_Service.exe, VBoxSVC.exe, WhatsApp.Root.exe, RustDesk.exe |
| Mirada | Pointing'04, 4 650 fotos | 3 922 | 75,47 % | 3,78 % | 72,78 % | No cumple | Solo giro horizontal: 86,06 % y FPR 0,67 %; la inclinación (mirar arriba o abajo) no se mide por defecto |
| IA por voz: similitud | 20 lecturas y 8 audios ajenos | 112 | 91,07 % | 0,00 % | 50,00 % | No cumple: la alerta no puede dispararse | Solo reconoce la mitad de las lecturas (falla con voz baja y ruido). La accuracy sale alta por los 92 negativos |

Fuente: código tests/eficacia/ (identidad.py, escritorio.py y escritorio/arnes.cjs, mirada.py y mirada/regla.ts, voz.py); evidencia tests/eficacia/corridas/EFFICACY-*/corrida-NN/metrics.json y report.md.

En la consulta a un asistente de IA, la regla exige similitud con el enunciado y una segunda voz sintética. En producción el detector de voz sintética no está activado (AUDIO_SYNTHETIC_MODE sin definir en los dos workers), así que esa alerta no puede dispararse: de 20 lecturas del enunciado, 0 habrían dado alerta. Lo que sí llega al docente es el habla misma (speech_detected), con su audio y su transcripción.

Límites de estas mediciones: las fotos públicas tienen mejor luz que una cámara web; la mirada se evalúa por fotograma y sin calibrar (el detector real exige 3 s seguidos y calibra el centro); la similitud tiene una sola persona y 4 enunciados; los monitores adicionales no se pudieron provocar en una prueba automática.

## Estrés escalonado con todos los servicios

Se aumentó la carga por escalones de 1, 5, 10, 30, 50, 100, 300 estudiantes simultáneos, 3,0 minutos cada uno, con todos los servicios activos: la API (ingreso, preguntas, respuestas, eventos y entrega simulados con Locust), la verificación facial con un rostro real (InsightFace en el worker de IA), una captura de cámara cada 30 s subida a Storage, y un fragmento de voz por estudiante transcrito con faster-whisper y comparado con el enunciado. Se registró la CPU y la memoria del VPS (6 vCPU, 12 GB) y de cada contenedor.

**Tabla 4.** *Resultados por escalón de estudiantes simultáneos*

| Estudiantes | Peticiones | Errores | p95 HTTP (ms) | Rostro P90 (ms) | Voz p95 (s) | Voz analizados | CPU máx | RAM máx (MiB) | kbps/estud. |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 377 | 0,00 % | 190 | 935 | 8,4 | 1/1 | 47,0 % | 4 874 | 52,6 |
| 5 | 591 | 0,00 % | 1 900 | 729 | 9,5 | 5/5 | 70,2 % | 5 219 | 61,8 |
| 10 | 846 | 0,00 % | 2 000 | 1 221 | 14,6 | 10/10 | 81,1 % | 5 278 | 60,1 |
| 30 | 1 835 | 0,00 % | 2 300 | 1 559 | 29,4 | 30/30 | 97,0 % | 5 570 | 54,1 |
| 50 | 2 574 | 0,00 % | 3 400 | 1 646 | 113,6 | 50/50 | 97,6 % | 5 655 | 27,2 |
| 100 | 4 553 | 0,00 % | 4 500 | 1 107 | 206,8 | 100/100 | 97,4 % | 5 751 | 10,5 |
| 300 | 6 643 | 0,74 % | 5 500 | 1 088 | 771,0 | 203/300 | 97,5 % | 5 924 | 2,4 |

Fuente: código tests/carga/escalones.py (con tests/carga/locustfile.py y tests/carga/recursos.py); evidencia tests/carga/corridas/STRESS-STEPS/corrida-02/metrics.json, report.md y step-N_stats.csv, step-N-host.csv, step-N-resources.csv por escalón.

**Figura 1.** *Latencia de la API y uso de CPU y memoria del VPS según los estudiantes simultáneos*

![Latencia de la API y uso de CPU y memoria del VPS según los estudiantes simultáneos](../tests/carga/corridas/STRESS-STEPS/corrida-02/g-escalones.png)

*Nota.* Fuente: Elaboración propia con tests/carga/corridas/STRESS-STEPS/corrida-02/metrics.json.

**Tabla 5.** *Capacidad del VPS y umbral para escalar en horizontal*

| Dimensión | Resultado |
|---|---|
| Memoria | 5 287 MiB de base + 2,55 MiB por estudiante; 85 % de la RAM ≈ 1 916 estudiantes |
| CPU | 77,4 % de base + 0,093 % por estudiante; 80 % de la CPU ≈ 28 estudiantes |
| API: p95 ≤ 500 ms | cumple hasta 1; incumple desde 5 |
| API: errores ≤ 1 % | cumple hasta 300; incumple desde ninguno (no se alcanzó) |
| Verificación facial: P90 ≤ 500 ms | cumple hasta 0; incumple desde 1 |
| Voz: p95 evento→análisis ≤ 10 s | cumple hasta 5; incumple desde 10 |

Fuente: código tests/carga/escalones.py, función capacidad(); evidencia tests/carga/corridas/STRESS-STEPS/corrida-02/metrics.json (clave «capacidad»).

Lectura: la API no tuvo ningún error hasta 100 estudiantes simultáneos y con 300 la tasa fue de 0,74 %, pero su p95 creció de 190 ms a 5 500 ms. En el escalón más alto, lo que más CPU usa es «worker IA» (634 % de un núcleo) y luego «api (réplicas)» (200 %). La memoria no limita: la recta llega al 85 % recién con ≈ 1 916 estudiantes. El límite es la CPU del único VPS, que comparten la IA, la API, la base de prueba y producción: el análisis de voz cumple su meta hasta 5 estudiantes y desde 10 la cola de audio crece con cada estudiante. Por eso el umbral para escalar en horizontal lo marca el worker de IA: más workers en un segundo nodo, antes que más réplicas de la API.

## Punto de quiebre y escalamiento horizontal

Se subió la carga del examen completo por HTTP (sin cámara ni voz) por escalones de estudiantes simultáneos hasta que el sistema cayó, con el autoescalador de producción sumando réplicas de la API (de 2 a 5; sube si la CPU media de las réplicas pasa del 70 % durante 45 s). Un escalón cae si los errores pasan del 5 % o el p95 pasa de 15 s.

**Tabla 6.** *Escalones hasta la caída, con las réplicas que fue sumando el autoescalador*

| Estudiantes | Peticiones | Errores | Mediana (ms) | p95 (ms) | Réplicas | CPU media máx | ¿Cae? |
|---|---|---|---|---|---|---|---|
| 240 | 5 831 | 0,00 % | 290 | 4 800 | 2 → 2 | 84,9 % | No |
| 480 | 10 598 | 0,00 % | 920 | 9 300 | 2 → 4 | 104,0 % | No |
| 1020 | 21 748 | 0,00 % | 3 800 | 11 000 | 4 → 4 | 79,6 % | No |
| 1500 | 29 202 | 0,00 % | 6 800 | 16 000 | 4 → 5 | 76,7 % | Cae |

Fuente: código tests/carga/quiebre.py y deploy/autoescalado/autoescalador.py; evidencia tests/carga/corridas/BREAKPOINT/corrida-02/metrics.json, autoescalado.csv y paso-<N>.html.

El sistema cae con 1500 estudiantes simultáneos: el p95 pasa de 15 s aunque casi no hay errores (las peticiones esperan, no fallan). El autoescalador sumó réplicas así: 2->3 a las 23:27:20 UTC con la CPU media en 97.3 %; 3->4 a las 23:28:34 UTC con la CPU media en 74.7 %; 4->5 a las 23:41:42 UTC con la CPU media en 63.5 % (la CPU anotada es la de esa medición; la decisión usa la media de las tres últimas). Con todos los servicios encendidos el límite llega mucho antes (ver el estrés escalonado): lo que satura primero la máquina es la IA, no la API.

## Carga: el examen completo con muchos estudiantes

Estas corridas usan solo la API por HTTP, como la usa un examen real (ingreso, sala, preguntas, respuestas, señales y entrega). No incluyen cámara, audio ni transcripción; esos servicios están en el estrés escalonado y en la cola de IA. Se separan para que ninguna cifra de miles de estudiantes se lea como «con todo encendido».

**Tabla 7.** *Examen completo por HTTP con Locust*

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

**Tabla 8.** *Alertas al docente por Supabase Realtime con estudiantes haciendo trampa a la vez*

| Estudiantes | Canales suscritos | Señales vistas | Alertas perdidas | p50 (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|---|---|---|
| 300 | 225 de 305 | 2874 de 2874 | 1 de 2458 | 639 | 3 052 | 4 724 |
| 600 | 227 de 610 | 1233 de 1233 | 0 de 1048 | 488 | 1 513 | 3 623 |

Fuente: código tests/carga/completa/tiempo_real.py; evidencia tests/carga/corridas/REALTIME/corrida-01/realtime-300.json y realtime-600.json.

Los canales que no llegan a suscribirse son el límite de conexiones simultáneas del plan gratuito de Supabase (unas 200); quien queda fuera sigue registrando sus señales, pero el docente no las ve en vivo sino al recargar.

## Servicio de IA por voz

**Tabla 9.** *Cola de IA por voz con worker real (faster-whisper small), 18/11*

| Audios a la vez | Analizados | Proceso p50 (s) | Cola p95 (s) | Total p95 (s) | Bajo 10 s | Último (s) |
|---|---|---|---|---|---|---|
| 1 | 1/1 | 36,4 | 0,4 | 36,8 | 0/1 | 37,7 |
| 1 | 1/1 | 23,5 | 0,4 | 23,9 | 0/1 | 25,1 |
| 1 | 1/1 | 18,8 | 1,3 | 20,1 | 0/1 | 20,8 |
| 5 | 5/5 | 22,6 | 40,9 | 64,2 | 0/5 | 65,2 |
| 10 | 10/10 | 22,7 | 96,5 | 122,2 | 0/10 | 124,3 |
| 30 | 30/30 | 25,0 | 342,1 | 376,7 | 0/30 | 405,9 |

Fuente: código tests/carga/completa/ia_audio.py; services/ai/tasks.py; evidencia tests/ia/corridas/AI-VOICE-QUEUE/corrida-01/ia.json.

El 18/11 un solo audio tardaba entre 20,1 y 36,8 s. Tras fijar los hilos de faster-whisper al límite de CPU del contenedor (commit 4d9852e), el estrés del 11/12 midió 8,4 s de p95 con un estudiante. Con varios audios a la vez el tiempo de proceso casi no cambia, pero la espera en la cola crece con cada audio: se escala con más workers, no con una CPU más rápida.

**Tabla 10.** *Codificador de similitud: PyTorch frente a ONNX*

| Variante | Disco (MiB) | RSS (MiB) | Carga (s) | Primera similitud (ms) | Coseno vs PyTorch |
|---|---|---|---|---|---|
| PyTorch FP32 (línea base) | 448,8 | 1 094 | 5,20 | 18,6 | 1,0000 |
| ONNX FP32 completo | 448,5 | 864 | 2,01 | 17,6 | 1,0000 |
| ONNX INT8 completo | 112,7 | 486 | 0,82 | 8,9 | 0,9887 |
| ONNX INT8 es_en (producción) | 54,2 | 221 | 0,36 | 8,8 | 0,9887 |

Fuente: código services/ai/spikes (exportación ONNX y medición de memoria); evidencia tests/ia/corridas/AI-MODELS/corrida-01/onnx-minilm-experiment.json (export_and_quantization, host_isolated_subprocess_memory, embedding_parity).

## Ancho de banda

**Tabla 11.** *Tráfico medido por escalón*

| Estudiantes | Respuestas HTTP (MB) | Subidas a Storage (MB) | Mbps medios | kbps por estudiante |
|---|---|---|---|---|
| 1 | 0,70 | 0,49 | 0,053 | 52,6 |
| 5 | 4,54 | 2,46 | 0,309 | 61,8 |
| 10 | 8,68 | 4,92 | 0,601 | 60,1 |
| 30 | 22,21 | 14,75 | 1,623 | 54,1 |
| 50 | 27,48 | 22,66 | 1,361 | 27,2 |
| 100 | 35,53 | 36,50 | 1,051 | 10,5 |
| 300 | 19,52 | 87,70 | 0,710 | 2,4 |

Fuente: código tests/carga/escalones.py, función medir(); evidencia tests/carga/corridas/STRESS-STEPS/corrida-02/metrics.json (clave «ancho_de_banda»).

Como no se envía video continuo (solo eventos, capturas cada 30 s y fragmentos de voz con habla), cada estudiante consume unos 57 kbps (media de los escalones con la CPU por debajo del 80 %: 1, 5 estudiantes). Cien estudiantes suman ≈ 5,7 Mbps entre bajada y subida. En los escalones saturados la cifra por estudiante baja, pero no porque necesiten menos: la API responde más lento y cada estudiante alcanza a hacer menos peticiones en el mismo tiempo.

## Disponibilidad: MTTR y MTBF

Se provocaron caídas reales: el proceso del contenedor se mata con SIGKILL desde el host (no con «docker kill», que la política de reinicio no trata como falla) mientras un sondeo pide la salud de la API cada 100 ms. El tiempo de recuperación va desde la caída hasta la primera respuesta correcta.

**Tabla 12.** *Tiempo medio de recuperación (MTTR) por escenario de falla*

| Escenario | Repeticiones | MTTR | Peor | Peticiones fallidas (media) | Corte visible (media) |
|---|---|---|---|---|---|
| Se cae una réplica de la API | 10 | 1,40 s | 2,40 s | 0,3 | 0,07 s |
| Se caen todas las réplicas de la API | 10 | 13,48 s | 24,75 s | 112,5 | 12,39 s |
| Se cae Redis (cola) | 10 | 1,23 s | 1,76 s | 0,0 | 0,00 s |

Fuente: código tests/carga/disponibilidad.py; evidencia tests/carga/corridas/AVAILABILITY/corrida-02/metrics.json y probe-<escenario>-<n>.csv.

**Tabla 13.** *Tiempo medio entre fallas (MTBF) observado en producción*

| Servicio | Horas observadas | Fallas | MTBF |
|---|---|---|---|
| ai-worker-rrcohr | 808 | 0 | > 808 h (sin fallas) |
| api-m4kgbc | 808 | 0 | > 808 h (sin fallas) |
| redis-60aco2 | 808 | 0 | > 808 h (sin fallas) |
| web-5gzl1w | 717 | 0 | > 717 h (sin fallas) |

Fuente: código tests/carga/disponibilidad.py (historial de tareas de Docker Swarm en producción, solo lectura); evidencia tests/carga/corridas/AVAILABILITY/corrida-02/metrics.json (clave «mtbf»).

Con A = MTBF / (MTBF + MTTR), tomando como MTBF de la API al menos las 808 h observadas sin fallas y como MTTR el de una réplica, la disponibilidad estimada es de al menos 100,0000 %. Si se cayeran todas las réplicas a la vez, el corte visible medido es de unos 12 s; por eso producción corre con dos réplicas o más.

## Seguridad

**Tabla 14.** *Casos de seguridad y resultado*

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

Fuente: código tests/seguridad/test_seguridad.py; evidencia tests/seguridad/corridas/SECURITY/corrida-06/results.json, junit.xml y output.txt.

## La web vista por el usuario

**Tabla 15.** *Lighthouse sobre producción (11/12)*

| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | LCP | TBT | CLS |
|---|---|---|---|---|---|---|---|---|
| login | desktop | 82 | 100 | 100 | 58 | 0.8 s | 350 ms | 0.04 |
| login | mobile | 77 | 100 | 100 | 54 | 3.0 s | 530 ms | 0.013 |
| portada | desktop | 83 | 100 | 100 | 58 | 0.7 s | 360 ms | 0 |
| portada | mobile | 67 | 100 | 100 | 58 | 3.6 s | 740 ms | 0 |
| privacidad | desktop | 99 | 100 | 100 | 54 | 0.7 s | 0 ms | 0 |
| privacidad | mobile | 91 | 100 | 100 | 54 | 3.0 s | 20 ms | 0 |
| registro | desktop | 79 | 100 | 100 | 58 | 0.7 s | 460 ms | 0.039 |
| registro | mobile | 66 | 100 | 100 | 54 | 3.0 s | 950 ms | 0.013 |

Fuente: código tests/web/lighthouse.sh; evidencia tests/web/corridas/LIGHTHOUSE/corrida-03/lh-<página>-<dispositivo>.json.

La accesibilidad y las buenas prácticas están al 100 % en todas las páginas. El SEO bajo es a propósito: la web responde con «X-Robots-Tag: noindex» porque una plataforma de exámenes no debe aparecer en buscadores. El rendimiento en móvil baja por el tiempo bloqueado al cargar la aplicación (TBT).

**Tabla 16.** *El borde de producción con 250 visitantes y 60 peticiones/s a la API (k6, 11/12)*

| Qué | Mediana (ms) | p95 (ms) | p99 (ms) | Umbral | Evaluación |
|---|---|---|---|---|---|
| Cada petición de los visitantes | 859 | 3 004 | 4 274 | p(95)<1000 | No cumple |
| Página completa con sus recursos | 2 249 | 5 815 | 7 336 | p(95)<3000 | No cumple |
| API (/health y CORS) | 43 | 539 | 819 | p(95)<500 | No cumple |

Fuente: código tests/carga/k6/borde.js; evidencia tests/carga/corridas/K6-EDGE/corrida-03/k6-borde.json.

No hubo errores en 40 174 peticiones y las 330 comprobaciones de seguridad bajo carga se cumplieron (413, 404 de archivos sensibles, 401 con token falso y cabeceras). La API responde holgada; lo que no cumple es la descarga de la web por 250 navegadores sin caché a la vez, que satura la salida del VPS.

Con 8 navegadores Chromium reales rindiendo con cámara y micrófono de prueba, el envío de señales tuvo un p95 de 328 ms sin errores y la vista del docente se mantuvo en 2,1 cuadros por segundo. Esa corrida encontró que el rostro ausente se informaba siempre con 3 s y no llegaba a alerta; se corrigió en el PR #120.

Fuente: código tests/carga/video/carga_video.py; evidencia tests/carga/corridas/BROWSERS/corrida-01/navegadores.json.
