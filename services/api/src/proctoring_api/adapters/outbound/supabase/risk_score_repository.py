"""Riesgo sobre `public.risk_scores` (una fila por estudiante y examen)."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from supabase import Client

from proctoring_api.domain.risk import MAX_SCORE, RiskAssessment


class SupabaseRiskScoreRepository:
    def __init__(self, client: Client) -> None:
        self._client = client

    def save(
        self, session_id: UUID, student_id: UUID, assessment: RiskAssessment, computed_at: datetime
    ) -> None:
        fila: dict[str, Any] = {
            "session_id": str(session_id),
            "student_id": str(student_id),
            # La columna va de 0 a 1; el dominio puntúa de 0 a 100.
            "score": assessment.score / MAX_SCORE,
            "breakdown": {
                "level": assessment.level.value,
                "signals": [
                    {
                        "event_type": s.event_type.value,
                        "count": s.count,
                        "total_duration_ms": s.total_duration_ms,
                        "points": s.points,
                        "max_severity": s.max_severity.value,
                    }
                    for s in assessment.signals
                ],
            },
            "computed_at": computed_at.isoformat(),
        }
        self._client.table("risk_scores").upsert(
            fila, on_conflict="session_id,student_id"
        ).execute()
