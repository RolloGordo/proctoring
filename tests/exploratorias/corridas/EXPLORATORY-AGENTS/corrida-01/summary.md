# EXPLORATORY-AGENTS — Tres agentes autónomos (docente, tramposo, atacante)

- **Tipo:** Exploratorias con agentes de IA
- **Fecha de la corrida:** 02/12/2026 · commit `2d424f5`
- **Qué cubre:** La web, la API y PostgREST del entorno aislado, usados por tres agentes como los usaría una persona (Chrome real y peticiones directas); sin la app de escritorio.
- **Entorno:** Entorno aislado en el VPS (web, 2 réplicas de la API, Redis, workers de IA, Supabase local) por túnel SSH. Agentes: 3 instancias de Claude trabajando en paralelo en Windows 11, cada una con sus propios scripts (Playwright con Google Chrome para la web; httpx para la API), sus cuentas de prueba y su carpeta de trabajo, con la consigna de no tocar producción ni el repositorio.
- **Código:** carpetas de trabajo de los tres agentes, fuera del repositorio (sus capturas y escenarios.json están en esta carpeta); tests/evidencias/ev_agentes_repro.py (reproducción); tests/informes/agentes.py.

Tres agentes de IA autónomos, cada uno con un perfil y sin guion fijo, usaron el sistema real y reportaron lo que encontraron; luego cada hallazgo se reprodujo de forma independiente. Busca lo que ninguna batería escrita de antemano previó. Se evalúa:

- Usabilidad y funcionalidad desde la mirada de un docente nuevo.
- La integridad del examen frente a un estudiante que intenta hacer trampa.
- La seguridad frente a un atacante con cuenta de estudiante.

## Resultados

| Métrica | Valor | Meta | Evaluación |
|---|---|---|---|
| Hallazgos reportados por los agentes | 26 | — | — |
| Hallazgos confirmados al reproducirlos | 24 de 26 | — | — |
| Confirmados de severidad crítica o alta | 7 | 0 | No cumple |
| Intentos de trampa y de ataque que el sistema resistió | 53 de 76 (70 %) | 100 % | No cumple |

## Hallazgos confirmados

| Hallazgo | Reproducción independiente (02/12) | Estado hoy |
|---|---|---|
| AD-01 (alta): No hay forma de ver las respuestas del estudiante ni de calificar las preguntas de desarrollo | — | Corregido; lo comprueba UNIT-API (tests/integration/http/test_grading_flow.py::TestElDocenteCalificaElDesarrollo) |
| AD-02 (media): Se puede crear un examen con fecha de inicio pasada y nace «terminado» sin aviso | — | Corregido; lo comprueba SEC-15 |
| AD-03 (media): Una respuesta numérica con coma decimal se guarda sin la coma (3,14 pasa a 314) | escrito 3,14 → campo '314' → guardado ['314'] | Corregido; lo comprueba UNIT-WEB (apps/web/src/lib/numero.test.ts) |
| AD-04 (media): No se puede quitar del curso a un estudiante matriculado, y el curso ya no se puede eliminar | — | Corregido; lo comprueba UNIT-API (tests/integration/http/test_courses.py::TestQuitarDelCurso) |
| AD-05 (media): «Cantidad de preguntas para cada estudiante» acepta más preguntas de las disponibles | — | Corregido; lo comprueba UNIT-API (tests/unit/application/test_edit_exam_session.py::TestCuantasPreguntasRecibe) |
| AD-08 (baja): Formato inconsistente de puntos y plurales («0.0 pts», «1 pts», «1 preguntas», «los 1 banco») | — | Corregido; lo comprueba UNIT-WEB (apps/web/src/lib/formato.test.ts, cantidad y puntos) |
| AD-09 (baja): La columna «Revisión» de Entregas muestra el verbo «Descartar» en vez del estado | — | Corregido; lo comprueba UNIT-WEB (apps/web/src/lib/formato.test.ts, nombreDecision) |
| AD-10 (baja): Los botones «Admitir» y «Rechazar» no tienen un nombre accesible distinto por estudiante | — | Corregido; aria-label por estudiante en apps/web/src/pages/Participantes.tsx (sin prueba automática) |
| AT-09 (alta): La API matricula sin código de acceso en cualquier examen, incluso de otro docente | HTTP 201 | Corregido; lo comprueba SEC-06 |
| AT-11 (alta): Un estudiante no admitido ni verificado puede responder por PostgREST y entregar con nota | insert 201, submit 200, nota 20.0 | Corregido; lo comprueba SEC-01 |
| AT-13 (alta): En un examen sin navegación hacia atrás se puede cambiar por PostgREST una respuesta ya enviada | API 400, base 200 | Corregido; lo comprueba SEC-01 |
| AT-19 (alta): Si el cliente bloquea los envíos de supervisión, el docente se queda sin señales y sin aviso | — | Corregido; lo comprueba UNIT-API (tests/integration/http/test_supervision_heartbeat.py) y UNIT-DESKTOP (latido.test.ts) |
| AT-05 (media): Tras entregar, el estudiante ve qué respuestas acertó aunque el docente desactivó el repaso | API 403, base 200 | Corregido; lo comprueba SEC-03 |
| AT-20 (media): Que se use la app de escritorio solo lo comprueba el cliente (window.api) | — | Mitigado; UNIT-API (tests/integration/http/test_supervision_heartbeat.py::TestFirmaDeLaApp); límites en ADR-0012 |
| AT-14 (media): El estudiante puede falsear el answered_at de sus respuestas | base 200 | Corregido; lo comprueba SEC-01 |
| AT-32 (baja): El estudiante ve los umbrales exactos de cada detector | — | Mitigado; UNIT-API (test_grading_flow.py::TestUmbralesQueVeElEstudiante); umbrales de cámara aceptados en ADR-0012 |
| AT-34 (baja): courses y course_enrollments responden 500 por recursión infinita en RLS | 500, 500 | Corregido; lo comprueba SEC-03 |
| AS-H01 (crítica): Un estudiante crea exámenes por PostgREST, se vuelve "docente" de ellos y con eso lee perfiles ajenos, matricula a otros, les aprueba la identidad y les emite decisiones de "falta confirmada" | crear examen como estudiante: HTTP 201 | Corregido; lo comprueba SEC-01, SEC-10 |
| AS-H02 (alta): Matrícula en cualquier examen sin código de acceso: POST /api/v1/exam/{session_id}/enroll no valida el código ni el curso | — | Corregido; lo comprueba SEC-06 |
| AS-H03 (media): POST /api/v1/evidence/upload-url firma subidas para exámenes en los que el estudiante no está matriculado, o que no existen | HTTP 201 | Corregido; lo comprueba SEC-07 |
| AS-H04 (media): Respuestas escritas directo en la tabla answers por PostgREST, saltándose las validaciones de la API (otra pregunta, otro examen, answered_at falso) | — | Corregido; lo comprueba SEC-01 |
| AS-H05 (baja): POST /api/v1/events acepta un evidence_path de otro examen u otro estudiante | — | Corregido; lo comprueba UNIT-API (tests/unit/domain/test_event.py::TestEvidencePath) |
| AS-H06 (baja): Recursión infinita en las políticas RLS de courses y course_enrollments | — | Corregido; lo comprueba SEC-03 |
| AS-H07 (media): El limitador de peticiones toma el sub de un JWT sin verificar: cualquiera puede bloquear a un estudiante concreto con tokens falsos | falsos [401, 401, 401, 401, 401, 401, 401, 401, 401, 401]; víctima 429 | Corregido; lo comprueba SEC-09 |

**22 de 24 corregidos, 2 mitigados y 0 sin corregir.** Cada corregido, salvo el que se indica, tiene un caso automático que falla si el hallazgo vuelve (los SEC-xx están en [SECURITY](../../../../seguridad/corridas/SECURITY/README.md)). Lo que queda abierto de los mitigados está en [ADR-0012](../../../../../docs/adr/0012-limites-de-confiar-en-el-cliente.md).

## Agentes

### Agente «docente nuevo»

El agente exploró durante unos 33 minutos la web del docente y la del estudiante. Flujos recorridos: Portada y login del docente; Panel vacío; Crear curso y matricular por correo (correo inexistente, inválido, en mayúsculas con espacios, duplicado y el del propio docente); Eliminar un curso con estudiantes; Bancos: crear banco con curso y nota; crear preguntas de los 6 tipos; validaciones de puntos y de varias correctas; lista, paginación y expansión; pestaña Configuración; Crear examen: validaciones (sin título, duración 0, tolerancia 500, fecha pasada), curso, banco y pool, niveles Básica, Estándar y Personalizada, dependencia de la reverificación, indicaciones; Editor del examen: Contenido con banco; Ajustes (pool, tope, guardar y recargar); Participantes: admisión manual de dos estudiantes; Vista del estudiante: código, consentimiento, sala, responder 7 preguntas y entregar; Entregas, Actividad, revisión del caso y decisión justificada (mínimo de 10 caracteres, solo espacios, persistencia); Modo oscuro (editor, entregas, caso); Vista móvil 390x844 (panel, editor, banco, crear examen).

El agente reportó 10 problemas nuevos; al reproducirlos de forma independiente se confirmaron 8. El más importante: no hay forma de calificar las preguntas de desarrollo (AD-01); y la coma decimal se pierde en las respuestas numéricas (AD-03).

### Agente «estudiante que intenta hacer trampa»

El agente hizo 34 intentos durante unos 28 minutos: conseguir la clave antes de entregar, cambiar respuestas, rendir sin ser admitido, apagar las señales, suplantar a otros y ver datos ajenos.

De 34 intentos, 22 fueron bloqueados o detectados y 12 funcionaron. Los que funcionaron se reprodujeron todos: la mayoría entra por PostgREST, saltándose la API (políticas RLS demasiado amplias en answers y en la matrícula).

### Agente «atacante con cuenta de estudiante»

El agente hizo 42 pruebas durante unos 38 minutos sobre IDOR, escalada de rol, RLS de cada tabla, Storage, Realtime, JWT, límite de peticiones, inyección y XSS, sin denegación de servicio.

De 42 pruebas, 31 resistieron y 11 encontraron una vulnerabilidad. La crítica (AS-H01) se reprodujo: la política RLS exam_sessions_teacher_all no comprueba el rol, así que un estudiante puede crear su propio examen y, desde él, leer perfiles y registrar decisiones falsas que la víctima ve.

### Reproducción independiente de los hallazgos

Un agente puede equivocarse; por eso ningún hallazgo entra al informe sin repetirlo por separado con un script propio.

26 hallazgos reportados; 24 confirmados, 2 no reproducidos aparte.

## Archivos de esta carpeta

- `ad-03-api.png`
- `ad-03.png`
- `agente-docente-06_final.png`
- `agente-docente-17_banco_expandido.png`
- `agente-docente-20_pasado.png`
- `agente-docente-25_pool50.png`
- `agente-docente-35_pi.png`
- `agente-docente-37_caso.png`
- `as-h01-a.png`
- `as-h01-b.png`
- `as-h03.png`
- `as-h07.png`
- `at-05.png`
- `at-09.png`
- `at-11.png`
- `at-13.png`
- `at-34.png`
- `escenarios.json`
- `repro/ad-03-api.png`
- `repro/ad-03.png`
- `repro/as-h01-a.png`
- `repro/as-h01-b.png`
- `repro/as-h03.png`
- `repro/as-h07.png`
- `repro/at-05.png`
- `repro/at-09.png`
- `repro/at-11.png`
- `repro/at-13.png`
- `repro/at-34.png`
- `repro/repro.json`
