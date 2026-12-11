"""Caso de uso RegisterAccount con el registro en memoria."""

from __future__ import annotations

import pytest

from proctoring_api.adapters.outbound.memory.account_registry import InMemoryAccountRegistry
from proctoring_api.adapters.outbound.memory.profile_repository import InMemoryProfileRepository
from proctoring_api.application.use_cases.register_account import RegisterAccount
from proctoring_api.domain.account import EmailAlreadyRegisteredError, InvalidAccountError
from proctoring_api.domain.user import UserRole


def _caso() -> tuple[RegisterAccount, InMemoryProfileRepository]:
    perfiles = InMemoryProfileRepository()
    return RegisterAccount(InMemoryAccountRegistry(perfiles)), perfiles


def test_registers_a_teacher_with_the_chosen_role() -> None:
    caso, perfiles = _caso()
    cuenta = caso.execute(
        email="Doc@upao.edu.pe",
        password="clave1234",
        full_name="Walter Cueva",
        role=UserRole.TEACHER,
    )
    assert cuenta.role is UserRole.TEACHER
    assert perfiles.get_role(cuenta.id) is UserRole.TEACHER
    assert perfiles.find_by_email("doc@upao.edu.pe") is not None


def test_same_email_twice_is_a_conflict_even_with_other_case() -> None:
    caso, _ = _caso()
    caso.execute(
        email="a@upao.edu.pe", password="clave1234", full_name="Ana Torres", role=UserRole.STUDENT
    )
    with pytest.raises(EmailAlreadyRegisteredError):
        caso.execute(
            email="A@UPAO.edu.pe",
            password="clave1234",
            full_name="Ana Torres",
            role=UserRole.STUDENT,
        )


def test_student_code_cannot_be_reused() -> None:
    caso, _ = _caso()
    caso.execute(
        email="a@upao.edu.pe",
        password="clave1234",
        full_name="Ana Torres",
        role=UserRole.STUDENT,
        student_code="000123456",
    )
    with pytest.raises(InvalidAccountError, match="código"):
        caso.execute(
            email="b@upao.edu.pe",
            password="clave1234",
            full_name="Beto Ruiz",
            role=UserRole.STUDENT,
            student_code="000123456",
        )


def test_invalid_data_never_reaches_the_registry() -> None:
    registro = InMemoryAccountRegistry()
    with pytest.raises(InvalidAccountError):
        RegisterAccount(registro).execute(
            email="x", password="clave1234", full_name="Ana Torres", role=UserRole.STUDENT
        )
    assert registro.contrasenas == {}
