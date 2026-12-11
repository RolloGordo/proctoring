"""Ver las respuestas de un estudiante y calificar sus desarrollos (hallazgo AD-01).

Antes el docente no veía ninguna respuesta y los desarrollos no tenían salida: la
nota quedaba parcial para siempre. Ahora el docente ve, pregunta por pregunta, lo
que contestó el estudiante y la corrección automática, y pone los puntos de cada
desarrollo. Al calificarlo se recalcula la nota con la misma regla que al
entregar (`score_exam`), así que nunca hay dos maneras de llegar a una nota.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from proctoring_api.application.exam_questions import questions_for
from proctoring_api.application.ports.answer_repository import AnswerRepository
from proctoring_api.application.ports.exam_session_repository import ExamSessionRepository
from proctoring_api.application.ports.participant_repository import ParticipantRepository
from proctoring_api.application.ports.question_bank_repository import QuestionBankRepository
from proctoring_api.application.ports.question_repository import QuestionRepository
from proctoring_api.application.session_access import ensure_teacher_owns_session
from proctoring_api.domain.answer import Answer
from proctoring_api.domain.errors import AuthorizationError, DomainError
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.grading import manual_grade, score_exam
from proctoring_api.domain.participant import SessionParticipant
from proctoring_api.domain.question import Question
from proctoring_api.domain.user import AuthenticatedUser


class NotSubmittedError(DomainError):
    """Se intentó calificar un examen que el estudiante todavía no entrega."""


@dataclass(frozen=True, slots=True)
class ReviewedAnswer:
    """Una pregunta del examen de ese estudiante y lo que respondió (o `None`)."""

    question: Question
    answer: Answer | None


@dataclass(frozen=True, slots=True)
class SubmissionAnswers:
    participant: SessionParticipant
    max_score: Decimal
    items: Sequence[ReviewedAnswer]
    #: Quedan desarrollos respondidos sin nota: la nota todavía es parcial.
    pending_manual: bool


class _SubmissionAccess:
    def __init__(
        self,
        sessions: ExamSessionRepository,
        participants: ParticipantRepository,
        questions: QuestionRepository,
        answers: AnswerRepository,
        banks: QuestionBankRepository | None = None,
    ) -> None:
        self._sessions = sessions
        self._participants = participants
        self._questions = questions
        self._answers = answers
        self._banks = banks

    def _load(
        self, session_id: UUID, student_id: UUID, actor: AuthenticatedUser | None
    ) -> tuple[ExamSession, SessionParticipant]:
        """La sesión y la matrícula, o el mismo 403 para lo ajeno y lo inexistente."""
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo el docente revisa las respuestas")
        ensure_teacher_owns_session(self._sessions, session_id, actor)
        sesion = self._sessions.find_by_id(session_id)
        participante = self._participants.find(session_id, student_id)
        if sesion is None or participante is None:
            raise AuthorizationError("No tienes acceso a este caso")
        return sesion, participante

    def _items(
        self, sesion: ExamSession, participante: SessionParticipant
    ) -> tuple[Sequence[Question], Sequence[Answer]]:
        # Las mismas preguntas que recibió ese estudiante (con bancos, su sorteo).
        preguntas = questions_for(sesion, participante.id, self._questions, self._banks)
        return preguntas, self._answers.list_by_participant(participante.id)


class ListSubmissionAnswers(_SubmissionAccess):
    """Las respuestas de un estudiante, pregunta por pregunta, para el docente."""

    def execute(
        self, session_id: UUID, student_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> SubmissionAnswers:
        sesion, participante = self._load(session_id, student_id, actor)
        preguntas, respuestas = self._items(sesion, participante)
        por_pregunta = {r.question_id: r for r in respuestas}
        return SubmissionAnswers(
            participant=participante,
            max_score=sesion.max_score,
            items=[ReviewedAnswer(p, por_pregunta.get(p.id)) for p in preguntas],
            pending_manual=score_exam(preguntas, respuestas).pending_manual,
        )


class GradeEssayAnswer(_SubmissionAccess):
    """El docente pone los puntos de un desarrollo y se recalcula la nota."""

    def execute(
        self,
        session_id: UUID,
        student_id: UUID,
        question_id: UUID,
        points: Decimal,
        *,
        actor: AuthenticatedUser | None = None,
    ) -> SubmissionAnswers:
        """Raises:
        AuthorizationError: si el examen no es del docente o el estudiante no participó.
        NotSubmittedError: si todavía no entrega.
        InvalidGradeError: si la pregunta no es un desarrollo o la nota está fuera de rango.
        DomainError: si esa pregunta no está en su examen o no la respondió.
        """
        sesion, participante = self._load(session_id, student_id, actor)
        if participante.submitted_at is None:
            raise NotSubmittedError("El estudiante todavía no entrega este examen")
        preguntas, respuestas = self._items(sesion, participante)

        pregunta = next((p for p in preguntas if p.id == question_id), None)
        if pregunta is None:
            raise DomainError("Esa pregunta no está en el examen de este estudiante")
        nota = manual_grade(pregunta, points)
        respuesta = next((r for r in respuestas if r.question_id == question_id), None)
        if respuesta is None:
            raise DomainError("El estudiante no respondió esa pregunta: ya vale cero")

        calificada = respuesta.graded(None, nota)
        self._answers.save_many([calificada])
        respuestas = [calificada if r.id == respuesta.id else r for r in respuestas]

        resultado = score_exam(preguntas, respuestas)
        actualizado = participante.with_score(float(resultado.on_scale(sesion.max_score)))
        self._participants.save(actualizado)
        por_pregunta = {r.question_id: r for r in respuestas}
        return SubmissionAnswers(
            participant=actualizado,
            max_score=sesion.max_score,
            items=[ReviewedAnswer(p, por_pregunta.get(p.id)) for p in preguntas],
            pending_manual=resultado.pending_manual,
        )
