"""Puerto para guardar la foto del riesgo de un estudiante al entregar."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol
from uuid import UUID

from proctoring_api.domain.risk import RiskAssessment


class RiskScoreRepository(Protocol):
    def save(
        self, session_id: UUID, student_id: UUID, assessment: RiskAssessment, computed_at: datetime
    ) -> None:
        """Guarda (o reemplaza) el riesgo de ese estudiante en ese examen."""
        ...
