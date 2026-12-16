# Licencia de los datos y la documentación

Los datos, resultados de pruebas y documentos **propios** de este repositorio se publican bajo
**Creative Commons Atribución 4.0 Internacional (CC BY 4.0)**:
<https://creativecommons.org/licenses/by/4.0/legalcode.es>

Puede copiarlos, redistribuirlos y adaptarlos para cualquier fin, también comercial, siempre que
cite la fuente:

> Silva Vega, H., Rodriguez Ruiz, R., Zevallos Bocanegra, P. y Limay Capristan, J. (2026).
> *Sistema de proctoring para exámenes virtuales* (equipo G14, Taller Integrador 1, UPAO).
> https://github.com/RolloGordo/proctoring

## Qué cubre

- `tests/**/corridas/` y `docs/evidence/`: corridas, logs, métricas y capturas de las pruebas.
- `docs/` (informes, guías, ADR, evidencias semanales) y `specs/`.
- `services/ai/results/` y los manifiestos y etiquetas propios de `services/ai/datasets/` y
  `apps/web/spikes/vision/datasets/`.

El **código** (todo lo demás) va bajo la licencia MIT de [`LICENSE`](LICENSE).

## Qué no cubre

Lo que es de terceros conserva su propia licencia, indicada en su archivo de procedencia:

- MediaSpeech (`services/ai/datasets/mediaspeech_es/provenance.json`), que ya es CC BY 4.0.
- Los modelos de IA (`services/ai/vision/modelos/PROCEDENCIA.json` y las dependencias de
  `services/ai/pyproject.toml`): faster-whisper, sentence-transformers, InsightFace, MediaPipe y
  otros. No se redistribuyen en el repositorio; se descargan al construir la imagen.

El repositorio no contiene audios, videos ni rostros de personas: las grabaciones con
consentimiento de los integrantes quedan fuera de git (ver `.gitignore`), y de los audios de
producción solo se publican tiempos agregados (ver `docs/entregables/revision-publicacion.md`).
