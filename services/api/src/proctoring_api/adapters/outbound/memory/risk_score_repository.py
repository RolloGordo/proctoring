"""Riesgo guardado en memoria: para pruebas y desarrollo local."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from proctoring_api.domain.risk import RiskAssessment


class InMemoryRiskScoreRepository:
    def __init__(self) -> None:
        self.guardados: dict[tuple[UUID, UUID], tuple[RiskAssessment, datetime]] = {}

    def save(
        self, session_id: UUID, student_id: UUID, assessment: RiskAssessment, computed_at: datetime
    ) -> None:
        self.guardados[(session_id, student_id)] = (assessment, computed_at)
