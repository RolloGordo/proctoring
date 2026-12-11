"""POST /api/v1/accounts: registro público de docentes y estudiantes."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration

URL = "/api/v1/accounts"
VALIDA = {
    "email": "ana@upao.edu.pe",
    "password": "clave1234",
    "full_name": "Ana Torres",
    "role": "student",
    "student_code": "000123456",
}


def test_register_student_returns_201_without_password(client: TestClient) -> None:
    r = client.post(URL, json=VALIDA)
    assert r.status_code == 201, r.text
    cuerpo = r.json()
    assert cuerpo["role"] == "student" and cuerpo["email"] == "ana@upao.edu.pe"
    assert "password" not in cuerpo


def test_register_teacher(client: TestClient) -> None:
    r = client.post(URL, json={**VALIDA, "email": "doc@upao.edu.pe", "role": "teacher"})
    assert r.status_code == 201 and r.json()["role"] == "teacher"


def test_duplicate_email_is_409(client: TestClient) -> None:
    assert client.post(URL, json=VALIDA).status_code == 201
    r = client.post(URL, json={**VALIDA, "student_code": None})
    assert r.status_code == 409
    assert "correo" in r.json()["detail"]


@pytest.mark.parametrize(
    "cambio",
    [
        {"email": "no-es-correo"},
        {"password": "corta"},
        {"full_name": "..."},
        {"student_code": "abc"},
    ],
)
def test_invalid_field_is_400_with_message(client: TestClient, cambio: dict[str, str]) -> None:
    r = client.post(URL, json={**VALIDA, **cambio})
    assert r.status_code == 400
    assert r.json()["detail"]


def test_unknown_role_or_extra_field_is_422(client: TestClient) -> None:
    assert client.post(URL, json={**VALIDA, "role": "admin"}).status_code == 422
    assert client.post(URL, json={**VALIDA, "is_admin": True}).status_code == 422


def test_registration_needs_no_token(authed_app) -> None:  # type: ignore[no-untyped-def]
    with TestClient(authed_app) as c:
        assert c.post(URL, json=VALIDA).status_code == 201
