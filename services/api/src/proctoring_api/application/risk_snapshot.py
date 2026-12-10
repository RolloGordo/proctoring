"""La foto del riesgo en `risk_scores` (SPEC-009 CA-1, hallazgos H-02 e IN-04).

El semáforo del docente se calcula al vuelo con los eventos; esta foto deja
constancia en la base de cómo estaba el caso. Se actualiza cuando una señal
levanta una alerta (es lo que cambia el semáforo) y al entregar. No se hace con
cada señal leve: bajo carga serían una lectura y una escritura más por cada
evento, y la foto solo cambia de forma apreciable con las alertas.

Si falla, lo que la disparó (el evento o la entrega) ya está guardado: se
registra en el log y no se le hace pagar al estudiante.
"""

from __future__ import annotations

import logging
from uuid import UUID

from proctoring_api.application.ports.clock import Clock
from proctoring_api.application.ports.event_repository import EventRepository
from proctoring_api.application.ports.risk_score_repository import RiskScoreRepository
from proctoring_api.domain.risk import assess_risk

logger = logging.getLogger(__name__)


def save_risk_snapshot(
    events: EventRepository | None,
    risk_scores: RiskScoreRepository | None,
    clock: Clock,
    session_id: UUID,
    student_id: UUID,
) -> None:
    if events is None or risk_scores is None:
        return
    try:
        eventos = events.list_by_session(session_id, student_id)
        risk_scores.save(session_id, student_id, assess_risk(eventos), clock.now())
    except Exception:
        logger.exception("No se pudo guardar el riesgo de %s en %s", student_id, session_id)
