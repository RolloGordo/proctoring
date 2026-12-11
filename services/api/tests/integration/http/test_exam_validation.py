"""POST/PATCH /api/v1/sessions rechazan lo que el PO probó a mano en la reunión de la semana 14."""

from __future__ import annotations

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from tests.conftest import NOW

pytestmark = pytest.mark.integration

URL = "/api/v1/sessions"


def cuerpo(**cambios: object) -> dict[str, object]:
    base = {
        "title": "Parcial",
        "starts_at": (NOW + timedelta(days=1)).isoformat(),
        "duration_minutes": 90,
    }
    return {**base, **cambios}


@pytest.mark.parametrize(
    ("cambios", "codigo"),
    [
        ({"starts_at": (NOW - timedelta(days=1)).isoformat()}, 400),
        ({"title": "..."}, 400),
        ({"duration_minutes": -5}, 422),
        ({"duration_minutes": 500}, 422),
        ({"entry_tolerance_minutes": 100}, 422),
        ({"entry_tolerance_minutes": -1}, 422),
        ({"duration_minutes": 20, "entry_tolerance_minutes": 30}, 400),
    ],
)
def test_invalid_exam_is_rejected(
    client: TestClient, cambios: dict[str, object], codigo: int
) -> None:
    r = client.post(URL, json=cuerpo(**cambios))
    assert r.status_code == codigo, r.text


def test_valid_exam_is_created(client: TestClient) -> None:
    assert client.post(URL, json=cuerpo()).status_code == 201


def test_cannot_move_an_exam_to_the_past(client: TestClient) -> None:
    examen = client.post(URL, json=cuerpo()).json()
    r = client.patch(
        f"{URL}/{examen['id']}", json={"starts_at": (NOW - timedelta(hours=2)).isoformat()}
    )
    assert r.status_code == 400
    assert "ya pasaron" in r.json()["detail"]


def test_editing_title_of_a_started_exam_still_works(client: TestClient) -> None:
    examen = client.post(
        URL, json=cuerpo(starts_at=(NOW - timedelta(minutes=2)).isoformat())
    ).json()
    r = client.patch(f"{URL}/{examen['id']}", json={"title": "Parcial corregido"})
    assert r.status_code == 200, r.text
