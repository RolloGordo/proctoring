"""Bancos de preguntas: crearlos, llenarlos y atarlos a un examen."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from proctoring_api.application.ports.answer_repository import AnswerRepository
from proctoring_api.application.ports.clock import Clock
from proctoring_api.application.ports.course_repository import CourseRepository
from proctoring_api.application.ports.exam_session_repository import ExamSessionRepository
from proctoring_api.application.ports.question_bank_repository import QuestionBankRepository
from proctoring_api.application.ports.question_repository import QuestionRepository
from proctoring_api.application.session_access import ensure_teacher_owns_session
from proctoring_api.application.use_cases.create_exam_session import DEFAULT_DEV_TEACHER_ID
from proctoring_api.application.use_cases.manage_questions import (
    MAX_QUESTIONS_PER_SESSION,
    NewQuestion,
)
from proctoring_api.domain.errors import AuthorizationError
from proctoring_api.domain.question import InvalidQuestionError, Question
from proctoring_api.domain.question_bank import InvalidQuestionBankError, QuestionBank
from proctoring_api.domain.user import AuthenticatedUser

#: Tope por banco. Mas generoso que el de un examen porque un banco es
#: precisamente el sitio donde se acumulan preguntas de varios años.
MAX_QUESTIONS_PER_BANK = 1000


@dataclass(frozen=True, slots=True)
class BankSummary:
    """Un banco con cuántas preguntas tiene."""

    bank: QuestionBank
    question_count: int
    attached_to_exam: bool = False


def ensure_teacher_owns_bank(
    banks: QuestionBankRepository, bank_id: UUID, actor: AuthenticatedUser | None
) -> QuestionBank:
    """Devuelve el banco si quien pregunta es su docente.

    Raises:
        AuthorizationError: si el banco no es suyo **o no existe**. Se responde lo
            mismo en los dos casos: distinguirlos permitiría averiguar qué bancos
            existen.
    """
    bank = banks.find_by_id(bank_id)
    if bank is None:
        raise AuthorizationError("No tienes acceso a este banco de preguntas")

    if actor is not None and (not actor.is_teacher or bank.teacher_id != actor.id):
        raise AuthorizationError("No tienes acceso a este banco de preguntas")

    return bank


class CreateQuestionBank:
    """Crea un banco. Solo un docente."""

    def __init__(
        self,
        banks: QuestionBankRepository,
        clock: Clock,
        dev_teacher_id: UUID = DEFAULT_DEV_TEACHER_ID,
        courses: CourseRepository | None = None,
    ) -> None:
        self._banks = banks
        self._clock = clock
        self._dev_teacher_id = dev_teacher_id
        self._courses = courses

    def execute(
        self,
        name: str,
        *,
        course_id: UUID | None = None,
        description: str | None = None,
        actor: AuthenticatedUser | None = None,
    ) -> QuestionBank:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo un docente puede crear un banco de preguntas")

        docente = actor.id if actor is not None else self._dev_teacher_id
        # SEC-06: igual que un examen, un banco solo cuelga de un curso propio.
        # Antes se aceptaba el curso de otro docente y la relación quedaba rota.
        if course_id is not None and self._courses is not None:
            curso = self._courses.find_by_id(course_id)
            if curso is None or curso.teacher_id != docente:
                raise AuthorizationError("No tienes acceso a ese curso")

        bank = QuestionBank.create(
            teacher_id=docente,
            name=name,
            course_id=course_id,
            description=description,
            created_at=self._clock.now(),
        )
        self._banks.save(bank)
        return bank


class ListQuestionBanks:
    """Los bancos del docente que pregunta, con cuántas preguntas tiene cada uno."""

    def __init__(
        self,
        banks: QuestionBankRepository,
        dev_teacher_id: UUID = DEFAULT_DEV_TEACHER_ID,
    ) -> None:
        self._banks = banks
        self._dev_teacher_id = dev_teacher_id

    def execute(self, *, actor: AuthenticatedUser | None = None) -> Sequence[BankSummary]:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo un docente tiene bancos propios")

        teacher_id = actor.id if actor is not None else self._dev_teacher_id
        bancos = self._banks.list_by_teacher(teacher_id)
        # El conteo llega en una consulta para todos, no una por banco.
        conteo = self._banks.count_questions([b.id for b in bancos])
        vinculados = self._banks.attached_to_sessions([b.id for b in bancos])
        return [
            BankSummary(
                bank=b,
                question_count=conteo.get(b.id, 0),
                attached_to_exam=b.id in vinculados,
            )
            for b in bancos
        ]


@dataclass(frozen=True, slots=True)
class BankChanges:
    name: str | None = None
    description: str | None = None
    course_id: UUID | None = None
    clear_description: bool = False
    clear_course: bool = False


class UpdateQuestionBank:
    """Edita los datos del banco sin alterar preguntas ni exámenes vinculados."""

    def __init__(self, banks: QuestionBankRepository, courses: CourseRepository) -> None:
        self._banks = banks
        self._courses = courses

    def execute(
        self,
        bank_id: UUID,
        changes: BankChanges,
        *,
        actor: AuthenticatedUser | None = None,
    ) -> BankSummary:
        bank = ensure_teacher_owns_bank(self._banks, bank_id, actor)
        course_id = None if changes.clear_course else changes.course_id or bank.course_id
        if course_id is not None:
            course = self._courses.find_by_id(course_id)
            if course is None or course.teacher_id != bank.teacher_id:
                raise AuthorizationError("No tienes acceso a ese curso")

        updated = QuestionBank.create(
            teacher_id=bank.teacher_id,
            name=changes.name if changes.name is not None else bank.name,
            course_id=course_id,
            description=(
                None
                if changes.clear_description
                else changes.description
                if changes.description is not None
                else bank.description
            ),
            created_at=bank.created_at,
            bank_id=bank.id,
        )
        self._banks.update(updated)
        return BankSummary(
            bank=updated,
            question_count=self._banks.count_questions([bank_id]).get(bank_id, 0),
            attached_to_exam=self._banks.is_attached_to_session(bank_id),
        )


class DeleteQuestionBank:
    """Elimina un banco vacío de uso, junto con sus preguntas."""

    def __init__(
        self,
        banks: QuestionBankRepository,
        questions: QuestionRepository,
        answers: AnswerRepository,
    ) -> None:
        self._banks = banks
        self._questions = questions
        self._answers = answers

    def execute(self, bank_id: UUID, *, actor: AuthenticatedUser | None = None) -> None:
        ensure_teacher_owns_bank(self._banks, bank_id, actor)
        if self._banks.is_attached_to_session(bank_id):
            raise InvalidQuestionBankError(
                "No se puede eliminar este banco porque está vinculado a un examen."
            )

        if any(
            self._answers.count_by_question(question.id) > 0
            for question in self._questions.list_by_bank(bank_id)
        ):
            raise InvalidQuestionBankError(
                "No se puede eliminar este banco porque tiene preguntas ya respondidas."
            )

        self._banks.delete(bank_id)


class ListBankQuestions:
    """Las preguntas de un banco, **con** sus respuestas correctas."""

    def __init__(self, banks: QuestionBankRepository, questions: QuestionRepository) -> None:
        self._banks = banks
        self._questions = questions

    def execute(
        self, bank_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[Question]:
        ensure_teacher_owns_bank(self._banks, bank_id, actor)
        return self._questions.list_by_bank(bank_id)


class AddQuestionsToBank:
    """Añade preguntas al banco. Es también el destino de la importación QTI."""

    def __init__(self, banks: QuestionBankRepository, questions: QuestionRepository) -> None:
        self._banks = banks
        self._questions = questions

    def ensure_can_add(self, bank_id: UUID, actor: AuthenticatedUser | None) -> None:
        """Raises:
        AuthorizationError: si el banco no es del docente.
        """
        ensure_teacher_owns_bank(self._banks, bank_id, actor)

    def execute(
        self,
        bank_id: UUID,
        nuevas: Sequence[NewQuestion],
        *,
        actor: AuthenticatedUser | None = None,
    ) -> Sequence[Question]:
        """Raises:
        AuthorizationError: si el banco no es del docente.
        InvalidQuestionError: si no se envía ninguna, si alguna viola una regla
            o si se pasa del tope del banco.
        """
        construidas = self.build(bank_id, nuevas, actor=actor)
        self._questions.save_many(construidas)
        return construidas

    def build(
        self,
        bank_id: UUID,
        nuevas: Sequence[NewQuestion],
        *,
        actor: AuthenticatedUser | None = None,
    ) -> list[Question]:
        """Las preguntas validadas como quedarían, **sin guardarlas**.

        La usa la vista previa de la importación QTI (antes devolvía 0
        preguntas: hallazgo F-03) y `execute` antes de guardar.
        """
        ensure_teacher_owns_bank(self._banks, bank_id, actor)

        if not nuevas:
            raise InvalidQuestionError("No se envio ninguna pregunta")

        ya_hay = self._questions.count_by_bank(bank_id)
        if ya_hay + len(nuevas) > MAX_QUESTIONS_PER_BANK:
            raise InvalidQuestionError(
                f"Un banco admite como maximo {MAX_QUESTIONS_PER_BANK} preguntas (tiene {ya_hay})"
            )

        # Se construyen todas antes de guardar ninguna: importando 40 preguntas de
        # un QTI, que la trigésima sea inválida no puede dejar 29 a medias.
        construidas = [
            Question.create(
                bank_id=bank_id,
                position=ya_hay + indice,
                question_type=nueva.question_type,
                statement=nueva.statement,
                points=nueva.points,
                options=nueva.options,
                correct_numeric_answer=nueva.correct_numeric_answer,
                numeric_tolerance=nueva.numeric_tolerance,
                correct_text_answer=nueva.correct_text_answer,
                source_format=nueva.source_format,
            )
            for indice, nueva in enumerate(nuevas, start=1)
        ]
        return construidas


class AttachBankToSession:
    """Ata un banco a un examen: a partir de ahí, el examen extrae de él."""

    def __init__(
        self,
        banks: QuestionBankRepository,
        sessions: ExamSessionRepository,
    ) -> None:
        self._banks = banks
        self._sessions = sessions

    def execute(
        self, session_id: UUID, bank_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> bool:
        """Devuelve `False` si ya estaba atado. Idempotente.

        Raises:
            AuthorizationError: si el examen o el banco no son del docente. Hacen
                falta **los dos**: sin comprobar el banco, un docente podría atar
                el banco de otro a su propio examen y leerlo entero por la puerta
                de atrás.
        """
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo un docente arma sus examenes")
        ensure_teacher_owns_session(self._sessions, session_id, actor)
        ensure_teacher_owns_bank(self._banks, bank_id, actor)

        return self._banks.attach_to_session(session_id, bank_id)


class DetachBankFromSession:
    """Quita un banco de un examen. Las preguntas del banco no se tocan."""

    def __init__(
        self,
        banks: QuestionBankRepository,
        sessions: ExamSessionRepository,
    ) -> None:
        self._banks = banks
        self._sessions = sessions

    def execute(
        self, session_id: UUID, bank_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> None:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo un docente arma sus examenes")
        ensure_teacher_owns_session(self._sessions, session_id, actor)
        ensure_teacher_owns_bank(self._banks, bank_id, actor)

        self._banks.detach_from_session(session_id, bank_id)


class ListSessionBanks:
    """De qué bancos extrae un examen, y cuántas preguntas suman."""

    def __init__(
        self,
        banks: QuestionBankRepository,
        sessions: ExamSessionRepository | None = None,
    ) -> None:
        self._banks = banks
        self._sessions = sessions

    def execute(
        self, session_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[BankSummary]:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo el docente ve como esta armado su examen")
        ensure_teacher_owns_session(self._sessions, session_id, actor)

        bancos = self._banks.list_session_banks(session_id)
        conteo = self._banks.count_questions([b.id for b in bancos])
        return [
            BankSummary(bank=b, question_count=conteo.get(b.id, 0), attached_to_exam=True)
            for b in bancos
        ]


__all__ = [
    "MAX_QUESTIONS_PER_BANK",
    "MAX_QUESTIONS_PER_SESSION",
    "AddQuestionsToBank",
    "AttachBankToSession",
    "BankSummary",
    "CreateQuestionBank",
    "DetachBankFromSession",
    "ListBankQuestions",
    "ListQuestionBanks",
    "ListSessionBanks",
    "ensure_teacher_owns_bank",
]
