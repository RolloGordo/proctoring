"""Latido de la app de escritorio y aviso cuando se corta (hallazgos AT-19 y AT-20).

El ataque que encontraron los agentes: en un navegador, definir `window.api` a
mano y rendir sin la app; o, dentro de la app, bloquear lo que manda con un 201
falso. En los dos casos el docente no recibía nada y el estudiante parecía
limpio. Ahora la app late y, si no late, el docente recibe un aviso.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from proctoring_api.adapters.outbound.hmac_attestation import sign
from proctoring_api.application.use_cases.manage_enrollment import DEFAULT_DEV_STUDENT_ID
from proctoring_api.application.use_cases.manage_questions import NewQuestion
from proctoring_api.domain.event import EventType
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.participant import SessionParticipant
from proctoring_api.domain.question import QuestionType
from proctoring_api.main import create_app

from tests.conftest import (
    CONTRACT_SESSION_ID,
    CONTRACT_STUDENT_ID,
    NOW,
    STUDENT_TOKEN,
    TEACHER_ID,
    _settings,
)

pytestmark = pytest.mark.integration

CLAVE = "clave-de-prueba-del-latido"


class Reloj:
    def __init__(self, momento: datetime) -> None:
        self.momento = momento

    def now(self) -> datetime:
        return self.momento

    def avanzar(self, segundos: int) -> None:
        self.momento += timedelta(seconds=segundos)


def montar(**ajustes: Any) -> tuple[TestClient, Any, Reloj, str, list[Any]]:
    reloj = Reloj(NOW)
    app = create_app(_settings(supervision_heartbeat_required=True, **ajustes), clock=reloj)
    sesion = ExamSession.create(
        teacher_id=TEACHER_ID,
        title="Parcial",
        starts_at=NOW - timedelta(minutes=5),
        duration_minutes=60,
    )
    app.state.session_repository.save(sesion)
    app.state.participant_repository.save(
        SessionParticipant.enroll(
            session_id=sesion.id, student_id=DEFAULT_DEV_STUDENT_ID, consented_at=NOW
        ).verified(NOW)
    )
    preguntas = app.state.add_questions.execute(
        sesion.id,
        [
            NewQuestion(
                question_type=QuestionType.NUMERIC,
                statement="Cuanto es 2 + 2",
                points=Decimal(1),
                correct_numeric_answer=Decimal(4),
            )
        ],
    )
    return TestClient(app), app, reloj, str(sesion.id), list(preguntas)


def responder(client: TestClient, sid: str, pregunta: Any) -> None:
    cuerpo = {"answers": [{"question_id": str(pregunta.id), "numeric_answer": "4"}]}
    assert client.put(f"/api/v1/exam/{sid}/answers", json=cuerpo).status_code == 200


def avisos_de_corte(app: Any, sid: str) -> list[Any]:
    eventos = app.state.event_repository.list_by_session(UUID(sid))
    return [e for e in eventos if e.event_type is EventType.SUPERVISION_LOST]


def test_quien_responde_sin_que_la_app_lata_genera_un_aviso() -> None:
    """AT-20: rendir en un navegador fingiendo ser la app; nunca llega un latido."""
    client, app, reloj, sid, [pregunta] = montar()
    reloj.avanzar(120)

    responder(client, sid, pregunta)

    [aviso] = avisos_de_corte(app, sid)
    assert aviso.metadata["reason"] == "no_heartbeat"
    alertas = app.state.alert_repository.list_by_session(UUID(sid))
    assert any(a.event_id == aviso.id for a in alertas)


def test_si_la_app_late_no_hay_aviso() -> None:
    client, app, reloj, sid, [pregunta] = montar()
    for _ in range(4):
        reloj.avanzar(30)
        assert client.post(f"/api/v1/exam/{sid}/heartbeat").status_code == 200

    responder(client, sid, pregunta)

    assert avisos_de_corte(app, sid) == []


def test_si_deja_de_latir_se_avisa_una_sola_vez() -> None:
    """AT-19: el cliente bloquea lo que manda la app."""
    client, app, reloj, sid, [pregunta] = montar()
    client.post(f"/api/v1/exam/{sid}/heartbeat")
    reloj.avanzar(100)

    responder(client, sid, pregunta)
    responder(client, sid, pregunta)
    participantes = client.get(f"/api/v1/sessions/{sid}/participants").json()

    [aviso] = avisos_de_corte(app, sid)
    assert aviso.metadata["reason"] == "heartbeat_stopped"
    assert participantes[0]["supervision_lost_at"] is not None


def test_cuando_vuelve_el_latido_un_corte_nuevo_avisa_otra_vez() -> None:
    client, app, reloj, sid, [pregunta] = montar()
    client.post(f"/api/v1/exam/{sid}/heartbeat")
    reloj.avanzar(100)
    responder(client, sid, pregunta)

    client.post(f"/api/v1/exam/{sid}/heartbeat")
    reloj.avanzar(100)
    responder(client, sid, pregunta)

    assert len(avisos_de_corte(app, sid)) == 2


def test_la_sala_del_docente_tambien_detecta_el_corte() -> None:
    client, app, reloj, sid, _ = montar()
    reloj.avanzar(120)

    client.get(f"/api/v1/sessions/{sid}/participants")

    assert len(avisos_de_corte(app, sid)) == 1


def test_un_estudiante_no_puede_registrar_el_corte_por_su_cuenta(
    authed_client: TestClient,
) -> None:
    respuesta = authed_client.post(
        "/api/v1/events",
        headers={"Authorization": f"Bearer {STUDENT_TOKEN}"},
        json={
            "session_id": str(CONTRACT_SESSION_ID),
            "student_id": str(CONTRACT_STUDENT_ID),
            "event_type": "supervision_lost",
            "started_at": NOW.isoformat(),
        },
    )

    assert respuesta.status_code == 400
    assert "lo registra el servidor" in respuesta.json()["detail"]


class TestFirmaDeLaApp:
    def test_con_clave_un_latido_sin_firma_se_rechaza_y_no_cuenta(self) -> None:
        client, app, reloj, sid, [pregunta] = montar(desktop_attestation_key=CLAVE)

        respuesta = client.post(f"/api/v1/exam/{sid}/heartbeat")
        reloj.avanzar(120)
        responder(client, sid, pregunta)

        assert respuesta.status_code == 403
        assert len(avisos_de_corte(app, sid)) == 1

    def test_con_la_firma_correcta_se_acepta_como_desktop(self) -> None:
        client, _, _, sid, _ = montar(desktop_attestation_key=CLAVE)
        firma = sign(
            CLAVE,
            session_id=UUID(sid),
            student_id=DEFAULT_DEV_STUDENT_ID,
            timestamp=int(NOW.timestamp()),
        )

        respuesta = client.post(
            f"/api/v1/exam/{sid}/heartbeat", headers={"X-Proctoring-Desktop": firma}
        )

        assert respuesta.status_code == 200
        assert respuesta.json() == {"client": "desktop"}

    def test_una_firma_de_otro_examen_no_vale(self) -> None:
        client, _, _, sid, _ = montar(desktop_attestation_key=CLAVE)
        firma = sign(
            CLAVE,
            session_id=TEACHER_ID,
            student_id=DEFAULT_DEV_STUDENT_ID,
            timestamp=int(NOW.timestamp()),
        )

        respuesta = client.post(
            f"/api/v1/exam/{sid}/heartbeat", headers={"X-Proctoring-Desktop": firma}
        )

        assert respuesta.status_code == 403

    def test_una_firma_vieja_no_vale(self) -> None:
        client, _, _, sid, _ = montar(desktop_attestation_key=CLAVE)
        firma = sign(
            CLAVE,
            session_id=UUID(sid),
            student_id=DEFAULT_DEV_STUDENT_ID,
            timestamp=int((NOW - timedelta(minutes=10)).timestamp()),
        )

        respuesta = client.post(
            f"/api/v1/exam/{sid}/heartbeat", headers={"X-Proctoring-Desktop": firma}
        )

        assert respuesta.status_code == 403


def test_apagado_solo_guarda_el_latido_y_no_avisa() -> None:
    """Hasta que todos tengan la app 1.2.0, el aviso se deja apagado."""
    reloj = Reloj(NOW)
    app = create_app(_settings(), clock=reloj)
    sesion = ExamSession.create(
        teacher_id=TEACHER_ID, title="Parcial", starts_at=NOW, duration_minutes=60
    )
    app.state.session_repository.save(sesion)
    app.state.participant_repository.save(
        SessionParticipant.enroll(
            session_id=sesion.id, student_id=DEFAULT_DEV_STUDENT_ID, consented_at=NOW
        ).verified(NOW)
    )
    client = TestClient(app)
    reloj.avanzar(300)

    client.get(f"/api/v1/sessions/{sesion.id}/participants")

    assert avisos_de_corte(app, str(sesion.id)) == []
