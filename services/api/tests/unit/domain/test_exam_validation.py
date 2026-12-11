"""Validación de campos al crear un examen (pedido del PO, reunión semana 14)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from proctoring_api.domain.exam_session import (
    ExamSession,
    InvalidExamSessionError,
    ensure_starts_in_future,
)

AHORA = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)


def crear(**cambios: object) -> ExamSession:
    datos: dict[str, object] = {
        "teacher_id": uuid4(),
        "title": "Parcial de Taller",
        "starts_at": AHORA + timedelta(days=1),
        "duration_minutes": 90,
        "entry_tolerance_minutes": 10,
    }
    return ExamSession.create(**{**datos, **cambios})  # type: ignore[arg-type]


@pytest.mark.parametrize("titulo", ["...", ". . .", "-", "a.", "¿?¿?"])
def test_title_without_letters_or_numbers_is_rejected(titulo: str) -> None:
    with pytest.raises(InvalidExamSessionError, match="letras o numeros"):
        crear(title=titulo)


def test_short_real_title_is_accepted() -> None:
    assert crear(title="EF1").title == "EF1"


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        ({"duration_minutes": 0}, "mayor que cero"),
        ({"duration_minutes": -30}, "mayor que cero"),
        ({"duration_minutes": 301}, "300"),
        ({"entry_tolerance_minutes": -1}, "negativa"),
        ({"entry_tolerance_minutes": 61}, "60"),
        ({"duration_minutes": 20, "entry_tolerance_minutes": 30}, "mayor que la duracion"),
    ],
)
def test_duration_and_tolerance_limits(cambios: dict[str, int], mensaje: str) -> None:
    with pytest.raises(InvalidExamSessionError, match=mensaje):
        crear(**cambios)


def test_limits_are_inclusive() -> None:
    assert crear(duration_minutes=300, entry_tolerance_minutes=60).duration_minutes == 300


def test_past_start_is_rejected_but_now_is_allowed() -> None:
    with pytest.raises(InvalidExamSessionError, match="ya pasaron"):
        ensure_starts_in_future(AHORA - timedelta(days=1), AHORA)
    with pytest.raises(InvalidExamSessionError):
        ensure_starts_in_future(AHORA - timedelta(minutes=6), AHORA)
    ensure_starts_in_future(AHORA - timedelta(minutes=4), AHORA)
    ensure_starts_in_future(AHORA + timedelta(hours=1), AHORA)
