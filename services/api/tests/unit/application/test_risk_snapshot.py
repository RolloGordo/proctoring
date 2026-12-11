"""H-02: al entregar queda guardada la foto del riesgo en `risk_scores`."""

from __future__ import annotations

from uuid import uuid4

from proctoring_api.adapters.outbound.memory.event_repository import InMemoryEventRepository
from proctoring_api.adapters.outbound.memory.participant_repository import (
    InMemoryParticipantRepository,
)
from proctoring_api.adapters.outbound.memory.risk_score_repository import (
    InMemoryRiskScoreRepository,
)
from proctoring_api.application.use_cases.manage_enrollment import SubmitExam
from proctoring_api.domain.participant import SessionParticipant
from proctoring_api.domain.user import AuthenticatedUser, UserRole

from tests.conftest import NOW, FixedClock


class _Falla:
    def save(self, *args: object) -> None:
        raise RuntimeError("la base no responde")


def _entregar(riesgos: object) -> tuple[SubmitExam, AuthenticatedUser, object]:
    participantes = InMemoryParticipantRepository()
    alumno = AuthenticatedUser(id=uuid4(), role=UserRole.STUDENT)
    sesion = uuid4()
    participantes.save(
        SessionParticipant.enroll(session_id=sesion, student_id=alumno.id, consented_at=NOW)
    )
    caso = SubmitExam(
        participantes,
        FixedClock(NOW),
        events=InMemoryEventRepository(),
        risk_scores=riesgos,  # type: ignore[arg-type]
    )
    return caso, alumno, sesion


def test_submit_saves_a_risk_snapshot() -> None:
    riesgos = InMemoryRiskScoreRepository()
    caso, alumno, sesion = _entregar(riesgos)
    caso.execute(sesion, actor=alumno)  # type: ignore[arg-type]
    evaluacion, cuando = riesgos.guardados[(sesion, alumno.id)]  # type: ignore[index]
    assert evaluacion.score == 0 and cuando == NOW


def test_a_failing_snapshot_does_not_undo_the_submission() -> None:
    caso, alumno, sesion = _entregar(_Falla())
    entregado = caso.execute(sesion, actor=alumno)  # type: ignore[arg-type]
    assert entregado.has_submitted


class TestSnapshotOnAlert:
    """IN-04 / SPEC-009 CA-1: cada alerta deja la foto del riesgo al día."""

    def _caso(self, riesgos: InMemoryRiskScoreRepository) -> tuple[object, object]:
        from proctoring_api.adapters.outbound.memory.alert_repository import (
            InMemoryAlertRepository,
        )
        from proctoring_api.adapters.outbound.memory.job_queue import InMemoryJobQueue
        from proctoring_api.application.use_cases.register_event import RegisterEvent

        return RegisterEvent(
            InMemoryEventRepository(),
            InMemoryJobQueue(),
            FixedClock(NOW),
            InMemoryAlertRepository(),
            risk_scores=riesgos,
        ), uuid4()

    def _evento(self, sesion: object, tipo: str, ms: int = 0) -> object:
        from datetime import timedelta

        from proctoring_api.application.use_cases.register_event import RegisterEventInput
        from proctoring_api.domain.event import EventType

        return RegisterEventInput(
            session_id=sesion,  # type: ignore[arg-type]
            student_id=ESTUDIANTE,
            event_type=EventType(tipo),
            started_at=NOW - timedelta(minutes=1),
            duration_ms=ms,
        )

    def test_an_alert_updates_the_snapshot(self) -> None:
        riesgos = InMemoryRiskScoreRepository()
        caso, sesion = self._caso(riesgos)
        caso.execute(self._evento(sesion, "extra_person"))  # type: ignore[attr-defined]
        evaluacion, _ = riesgos.guardados[(sesion, ESTUDIANTE)]  # type: ignore[index]
        assert evaluacion.score > 0

    def test_a_minor_signal_does_not_write(self) -> None:
        riesgos = InMemoryRiskScoreRepository()
        caso, sesion = self._caso(riesgos)
        caso.execute(self._evento(sesion, "focus_lost", 500))  # type: ignore[attr-defined]
        assert riesgos.guardados == {}


ESTUDIANTE = uuid4()
