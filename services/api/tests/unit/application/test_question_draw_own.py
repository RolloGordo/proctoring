"""F-01 / F-02: mezclar y «cuántas recibe» también con preguntas propias; y mezclar opciones."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from proctoring_api.adapters.outbound.memory.question_repository import InMemoryQuestionRepository
from proctoring_api.application.exam_questions import questions_for
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.question import Question, QuestionType
from proctoring_api.domain.question_bank import shuffle_options


def _examen(**cambios: object) -> ExamSession:
    return ExamSession.create(
        teacher_id=uuid4(),
        title="Parcial",
        starts_at=datetime(2026, 12, 11, 10, tzinfo=UTC),
        duration_minutes=60,
        **cambios,  # type: ignore[arg-type]
    )


def _preguntas(examen: ExamSession, n: int) -> InMemoryQuestionRepository:
    return InMemoryQuestionRepository(
        [
            Question.create(
                position=i,
                session_id=examen.id,
                question_type=QuestionType.MULTIPLE_CHOICE,
                statement=f"Pregunta {i}",
                options=[("A", True), ("B", False), ("C", False), ("D", False)],
            )
            for i in range(1, n + 1)
        ]
    )


def _orden(examen: ExamSession, repo: InMemoryQuestionRepository, alumno: object) -> list[str]:
    return [p.statement for p in questions_for(examen, alumno, repo)]  # type: ignore[arg-type]


def test_own_questions_are_shuffled_per_student_and_stable() -> None:
    examen = _examen(shuffle_questions=True)
    repo = _preguntas(examen, 10)
    alumnos = [uuid4() for _ in range(5)]
    ordenes = [_orden(examen, repo, a) for a in alumnos]
    assert len({tuple(o) for o in ordenes}) > 1, "todos recibieron el mismo orden"
    assert all(sorted(o) == sorted(ordenes[0]) for o in ordenes)
    assert _orden(examen, repo, alumnos[0]) == ordenes[0], "recargar cambió el orden"


def test_without_shuffle_own_questions_keep_their_order() -> None:
    examen = _examen(shuffle_questions=False)
    repo = _preguntas(examen, 5)
    assert _orden(examen, repo, uuid4()) == [f"Pregunta {i}" for i in range(1, 6)]


def test_pool_size_applies_to_own_questions() -> None:
    examen = _examen(shuffle_questions=False, question_pool_size=3)
    repo = _preguntas(examen, 10)
    assert len(_orden(examen, repo, uuid4())) == 3


def test_options_are_shuffled_deterministically_and_renumbered() -> None:
    examen = _examen()
    pregunta = _preguntas(examen, 1).list_by_session(examen.id)[0].for_student()
    alumno = uuid4()
    una = shuffle_options(pregunta, session_id=examen.id, participant_id=alumno)
    otra = shuffle_options(pregunta, session_id=examen.id, participant_id=alumno)
    assert una == otra
    assert sorted(o.option_text for o in una.options) == ["A", "B", "C", "D"]
    assert [o.position for o in una.options] == [1, 2, 3, 4]
    distintos = {
        tuple(
            o.option_text
            for o in shuffle_options(pregunta, session_id=examen.id, participant_id=uuid4()).options
        )
        for _ in range(10)
    }
    assert len(distintos) > 1
