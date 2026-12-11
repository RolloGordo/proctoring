"""Reglas del registro de cuentas (domain/account.py)."""

from __future__ import annotations

import pytest

from proctoring_api.domain.account import InvalidAccountError, NewAccount
from proctoring_api.domain.user import UserRole

BASE = {
    "email": "ana.torres@upao.edu.pe",
    "password": "clave1234",
    "full_name": "Ana Torres",
    "role": UserRole.STUDENT,
}


def crear(**cambios: object) -> NewAccount:
    return NewAccount.create(**{**BASE, **cambios})  # type: ignore[arg-type]


def test_valid_account_is_normalized() -> None:
    c = crear(
        email="  Ana.Torres@UPAO.edu.pe ", full_name="  ana   Torres  ", student_code="000 123 456"
    )
    assert c.email == "ana.torres@upao.edu.pe"
    assert c.full_name == "ana Torres"
    assert c.student_code == "000123456"


def test_teacher_never_keeps_a_student_code() -> None:
    assert crear(role=UserRole.TEACHER, student_code="000123456").student_code is None


def test_accepts_accents_hyphen_and_apostrophe() -> None:
    assert crear(full_name="José Ñañez-O'Brien").full_name == "José Ñañez-O'Brien"


@pytest.mark.parametrize(
    ("campo", "valor", "mensaje"),
    [
        ("email", "sin-arroba", "correo"),
        ("email", "a@b", "correo"),
        ("email", "a b@upao.edu.pe", "correo"),
        ("full_name", "...", "letras"),
        ("full_name", "Ana", "apellido"),
        ("full_name", "Ana 123", "letras"),
        ("full_name", "Al", "entre"),
        ("password", "corta1", "al menos 8"),
        ("password", "soloLetras", "letra y un número"),
        ("password", "12345678", "letra y un número"),
        ("password", " clave1234", "espacios"),
        ("password", "a1" * 40, "72"),
        ("student_code", "ABC123", "números"),
        ("student_code", "123", "números"),
    ],
)
def test_invalid_data_is_rejected_with_a_clear_message(
    campo: str, valor: str, mensaje: str
) -> None:
    with pytest.raises(InvalidAccountError, match=mensaje):
        crear(**{campo: valor})
