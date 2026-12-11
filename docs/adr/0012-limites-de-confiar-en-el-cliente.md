# ADR-0012 — Lo que corre en el equipo del estudiante se puede manipular: qué se protege y qué se acepta

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-11 |
| **Decide** | Silva Vega, Héctor (Project Manager) |
| **Origen** | Hallazgos AT-19, AT-20 y AT-32 de las pruebas exploratorias con agentes (`docs/evidence/EXPLORATORY-AGENTS`) |

## Contexto

El [ADR-0004](0004-deteccion-liviana-cliente-sin-video-continuo.md) decide que la detección corre en el
equipo del estudiante y que no se envía video continuo. La consecuencia, que los agentes de prueba
encontraron el 02/12/2026, es que un estudiante con conocimientos puede:

- **AT-19:** bloquear lo que manda la app (responder con un 201 falso a sus propias peticiones). El docente
  no recibía nada y el estudiante parecía limpio.
- **AT-20:** rendir en un navegador normal definiendo `window.api` a mano, sin la app de escritorio ni su
  vigilancia de ventana, monitores y programas.
- **AT-32:** leer los umbrales exactos de cada detector (por ejemplo, el giro de cabeza que cuenta como
  «mirada fuera de pantalla») y quedarse justo por debajo.

## Decisión

**1. La ausencia de supervisión se vuelve una señal (AT-19, AT-20).** El proceso principal de la app late
cada 30 s (`apps/desktop/src/main/latido.ts`). Si no late durante 90 s mientras el estudiante puede
rendir, la API registra `supervision_lost` y el docente recibe la alerta, una vez por corte
(`services/api/src/proctoring_api/application/use_cases/supervision_heartbeat.py`). Se comprueba al
guardar respuestas, que es justo lo que hace quien rinde sin supervisión, y al mirar el docente la sala.

El latido va firmado con HMAC (`X-Proctoring-Desktop`) con una clave que se hornea en el instalador
(`PROCTORING_DESKTOP_KEY`) y que la API conoce (`DESKTOP_ATTESTATION_KEY`).

**2. Al estudiante solo le llegan los umbrales que su equipo necesita (AT-32).** Los que decide el
servidor (similitud de voz con el enunciado, voz sintética, similitud facial, intervalo de
reverificación, cantidad de voces o de monitores) ya no viajan al estudiante
(`SERVER_ONLY_SETTINGS` en `domain/exam_session.py`). El docente los sigue viendo todos.

## Lo que se acepta, y por qué

- **Los umbrales de la cámara siguen siendo visibles.** La mirada, los objetos y el rostro se detectan en
  el equipo del estudiante; para detectar hace falta el umbral. Ocultarlo exige mover la detección al
  servidor, y eso es enviar video continuo, que el ADR-0004 descarta. Mandarle al cliente un umbral más
  bajo y filtrar en el servidor duplica el tráfico y las capturas que se suben: la prueba de estrés
  (`docs/evidence/STRESS-STEPS`) mostró que la CPU ya es el límite con 10 estudiantes.
- **La firma del latido se puede extraer.** La clave está dentro del instalador. Lo que consigue es
  subir el listón de «una línea en la consola del navegador» a «desarmar el instalador», y que el
  docente vea si el latido venía firmado (`desktop`) o no (`desktop_unverified`).
- **Un cliente que falsifica latidos y bloquea solo los eventos no se detecta por el latido.** Para eso
  haría falta comparar lo que la app dice haber enviado con lo que llegó; queda como trabajo futuro.

El sistema sigue siendo un auditor, no un juez: un `supervision_lost` puede ser un corte de red largo.
Por eso es de severidad media y lo resuelve el docente con la evidencia.

## Despliegue

El aviso se enciende con `SUPERVISION_HEARTBEAT_REQUIRED=true` **después** de que todos los estudiantes
tengan la app 1.2.0 o posterior: con una versión anterior, que no late, todos saltarían como «sin
supervisión». La migración `20261211090000_supervision_heartbeat.sql` va antes que la API nueva.
