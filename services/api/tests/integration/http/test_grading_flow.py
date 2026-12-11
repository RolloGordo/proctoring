"""Entregar un examen y ver la nota en el panel: el recorrido completo."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient

from proctoring_api.application.use_cases.manage_enrollment import DEFAULT_DEV_STUDENT_ID
from proctoring_api.application.use_cases.manage_questions import NewQuestion
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.participant import SessionParticipant
from proctoring_api.domain.question import QuestionType

from tests.conftest import (
    CONTRACT_STUDENT_ID,
    NOW,
    STUDENT_TOKEN,
    TEACHER_ID,
    TEACHER_TOKEN,
)

pytestmark = pytest.mark.integration


def examen_con_tres_preguntas(app: Any) -> tuple[str, list[Any]]:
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
                question_type=QuestionType.MULTIPLE_CHOICE,
                statement="Opcion multiple",
                points=Decimal(2),
                options=[("Correcta", True), ("Incorrecta", False)],
            ),
            NewQuestion(
                question_type=QuestionType.NUMERIC,
                statement="Numerica",
                points=Decimal(3),
                correct_numeric_answer=Decimal(10),
            ),
            NewQuestion(
                question_type=QuestionType.ESSAY, statement="Desarrollo", points=Decimal(5)
            ),
        ],
    )
    return str(sesion.id), list(preguntas)


def responder(client: TestClient, sid: str, preguntas: list[Any], *, acertar: bool) -> None:
    opcion = preguntas[0].options[0 if acertar else 1].id
    cuerpo = {
        "answers": [
            {"question_id": str(preguntas[0].id), "selected_option_id": str(opcion)},
            {"question_id": str(preguntas[1].id), "numeric_answer": "10" if acertar else "99"},
            {"question_id": str(preguntas[2].id), "text_answer": "Mi desarrollo"},
        ]
    }
    assert client.put(f"/api/v1/exam/{sid}/answers", json=cuerpo).status_code == 200


def test_al_entregar_se_califica_lo_que_se_corrige_solo(client: TestClient, app: Any) -> None:
    sid, preguntas = examen_con_tres_preguntas(app)
    responder(client, sid, preguntas, acertar=True)

    entrega = client.post(f"/api/v1/exam/{sid}/submit")

    assert entrega.status_code == 200, entrega.text
    # 2 + 3 ganados de 10 puntos, llevados a la escala del examen (20 por
    # defecto, que es la peruana): 5/10 * 20 = 10. El desarrollo de 5 puntos
    # sigue esperando al docente, asi que la nota es parcial.
    assert entrega.json()["score"] == 10.0


def test_quien_falla_todo_gana_cero_no_nulo(client: TestClient, app: Any) -> None:
    sid, preguntas = examen_con_tres_preguntas(app)
    responder(client, sid, preguntas, acertar=False)

    entrega = client.post(f"/api/v1/exam/{sid}/submit")

    # Cero es una nota; "sin nota" es otra cosa.
    assert entrega.json()["score"] == 0.0


def test_el_panel_muestra_la_nota_el_maximo_y_que_falta_un_desarrollo(
    client: TestClient, app: Any
) -> None:
    sid, preguntas = examen_con_tres_preguntas(app)
    responder(client, sid, preguntas, acertar=True)
    client.post(f"/api/v1/exam/{sid}/submit")

    [examen] = client.get("/api/v1/me/exams").json()

    # La nota se lee "10 de 20", no "5 de 10": el estudiante ve su nota en la
    # escala del examen, no el reparto de puntos entre preguntas.
    assert examen["score"] == 10.0
    assert examen["max_score"] == 20.0
    assert examen["pending_manual_review"] is True


def test_la_correccion_queda_en_cada_respuesta(client: TestClient, app: Any) -> None:
    sid, preguntas = examen_con_tres_preguntas(app)
    responder(client, sid, preguntas, acertar=True)
    client.post(f"/api/v1/exam/{sid}/submit")

    participante = app.state.participant_repository.find(
        preguntas[0].session_id, DEFAULT_DEV_STUDENT_ID
    )
    guardadas = {
        a.question_id: a for a in app.state.answer_repository.list_by_participant(participante.id)
    }

    assert guardadas[preguntas[0].id].is_correct is True
    assert guardadas[preguntas[0].id].points_awarded == Decimal(2)
    # El desarrollo queda sin corregir: ni acierto ni error, sin puntos.
    assert guardadas[preguntas[2].id].is_correct is None
    assert guardadas[preguntas[2].id].points_awarded is None


def test_el_estudiante_no_ve_el_acierto_hasta_entregar(client: TestClient, app: Any) -> None:
    # Mientras rinde, guardar una respuesta no revela si acerto.
    sid, preguntas = examen_con_tres_preguntas(app)

    respuesta = client.put(
        f"/api/v1/exam/{sid}/answers",
        json={
            "answers": [
                {
                    "question_id": str(preguntas[0].id),
                    "selected_option_id": str(preguntas[0].options[0].id),
                }
            ]
        },
    )

    assert "is_correct" not in respuesta.text
    assert "score" not in respuesta.text


class TestElDocenteCalificaElDesarrollo:
    """AD-01: el docente no veía las respuestas ni podía calificar un desarrollo."""

    def entregado(self, client: TestClient, app: Any) -> tuple[str, list[Any]]:
        sid, preguntas = examen_con_tres_preguntas(app)
        responder(client, sid, preguntas, acertar=True)
        assert client.post(f"/api/v1/exam/{sid}/submit").status_code == 200
        return sid, preguntas

    def url(self, sid: str) -> str:
        return f"/api/v1/sessions/{sid}/students/{DEFAULT_DEV_STUDENT_ID}"

    def test_ve_cada_respuesta_con_su_correccion(self, client: TestClient, app: Any) -> None:
        sid, preguntas = self.entregado(client, app)

        datos = client.get(f"{self.url(sid)}/answers")

        assert datos.status_code == 200, datos.text
        cuerpo = datos.json()
        assert cuerpo["pending_manual"] is True
        assert cuerpo["score"] == 10.0
        por_id = {item["question"]["id"]: item for item in cuerpo["items"]}
        assert por_id[str(preguntas[0].id)]["answer"]["is_correct"] is True
        desarrollo = por_id[str(preguntas[2].id)]
        assert desarrollo["answer"]["text_answer"] == "Mi desarrollo"
        assert desarrollo["answer"]["points_awarded"] is None

    def test_calificarlo_completa_la_nota(self, client: TestClient, app: Any) -> None:
        sid, preguntas = self.entregado(client, app)

        respuesta = client.put(
            f"{self.url(sid)}/answers/{preguntas[2].id}/grade", json={"points": "4"}
        )

        assert respuesta.status_code == 200, respuesta.text
        # 2 + 3 + 4 de 10 puntos → 18/20, y ya no es parcial.
        assert respuesta.json()["score"] == 18.0
        assert respuesta.json()["pending_manual"] is False
        [examen] = client.get("/api/v1/me/exams").json()
        assert examen["score"] == 18.0
        assert examen["pending_manual_review"] is False

    def test_volver_a_calificar_reemplaza_la_nota(self, client: TestClient, app: Any) -> None:
        sid, preguntas = self.entregado(client, app)
        url = f"{self.url(sid)}/answers/{preguntas[2].id}/grade"
        client.put(url, json={"points": "5"})

        respuesta = client.put(url, json={"points": "0"})

        assert respuesta.json()["score"] == 10.0

    @pytest.mark.parametrize("puntos", ["-1", "5.5"])
    def test_rechaza_una_nota_fuera_de_rango(
        self, client: TestClient, app: Any, puntos: str
    ) -> None:
        sid, preguntas = self.entregado(client, app)

        respuesta = client.put(
            f"{self.url(sid)}/answers/{preguntas[2].id}/grade", json={"points": puntos}
        )

        assert respuesta.status_code in (400, 422)

    def test_no_se_califica_a_mano_una_que_se_corrige_sola(
        self, client: TestClient, app: Any
    ) -> None:
        sid, preguntas = self.entregado(client, app)

        respuesta = client.put(
            f"{self.url(sid)}/answers/{preguntas[0].id}/grade", json={"points": "0"}
        )

        assert respuesta.status_code == 400
        assert "solo los desarrollos" in respuesta.json()["detail"]

    def test_no_se_califica_antes_de_la_entrega(self, client: TestClient, app: Any) -> None:
        sid, preguntas = examen_con_tres_preguntas(app)
        responder(client, sid, preguntas, acertar=True)

        respuesta = client.put(
            f"{self.url(sid)}/answers/{preguntas[2].id}/grade", json={"points": "3"}
        )

        assert respuesta.status_code == 400
        assert "todavía no entrega" in respuesta.json()["detail"]


class TestSoloElDocenteDuenoVeLasRespuestas:
    def sesion(self, app: Any) -> ExamSession:
        sesion = ExamSession.create(
            teacher_id=TEACHER_ID, title="Parcial", starts_at=NOW, duration_minutes=60
        )
        app.state.session_repository.save(sesion)
        app.state.participant_repository.save(
            SessionParticipant.enroll(
                session_id=sesion.id, student_id=CONTRACT_STUDENT_ID, consented_at=NOW
            )
        )
        return sesion

    def test_un_estudiante_recibe_403(self, authed_client: TestClient, authed_app: Any) -> None:
        sesion = self.sesion(authed_app)

        respuesta = authed_client.get(
            f"/api/v1/sessions/{sesion.id}/students/{CONTRACT_STUDENT_ID}/answers",
            headers={"Authorization": f"Bearer {STUDENT_TOKEN}"},
        )

        assert respuesta.status_code == 403

    def test_el_docente_dueno_las_ve(self, authed_client: TestClient, authed_app: Any) -> None:
        sesion = self.sesion(authed_app)

        respuesta = authed_client.get(
            f"/api/v1/sessions/{sesion.id}/students/{CONTRACT_STUDENT_ID}/answers",
            headers={"Authorization": f"Bearer {TEACHER_TOKEN}"},
        )

        assert respuesta.status_code == 200, respuesta.text


class TestUmbralesQueVeElEstudiante:
    """AT-32: los umbrales que decide el servidor no viajan al estudiante."""

    def test_mis_examenes_no_trae_los_umbrales_del_servidor(
        self, client: TestClient, app: Any
    ) -> None:
        from proctoring_api.domain.exam_session import SupervisionModule, SupervisionPreset

        sesion = ExamSession.create(
            teacher_id=TEACHER_ID,
            title="Parcial con voz",
            starts_at=NOW - timedelta(minutes=5),
            duration_minutes=60,
            preset=SupervisionPreset.STRICT,
        )
        app.state.session_repository.save(sesion)
        app.state.participant_repository.save(
            SessionParticipant.enroll(
                session_id=sesion.id, student_id=DEFAULT_DEV_STUDENT_ID, consented_at=NOW
            )
        )
        assert "similarity_threshold" in sesion.modules[SupervisionModule.AI_VOICE]

        [examen] = client.get("/api/v1/me/exams").json()

        assert "similarity_threshold" not in examen["modules"]["ai_voice"]
        assert "synthetic_threshold" not in examen["modules"]["ai_voice"]
        assert "similarity_threshold" not in examen["modules"]["face_verification"]
        # Los de la cámara siguen: la detección corre en su equipo.
        assert examen["modules"]["gaze"]["yaw_degrees"] == 25

    def test_el_docente_sigue_viendo_todos(self, client: TestClient, app: Any) -> None:
        from proctoring_api.domain.exam_session import SupervisionPreset

        sesion = ExamSession.create(
            teacher_id=TEACHER_ID,
            title="Parcial con voz",
            starts_at=NOW + timedelta(days=1),
            duration_minutes=60,
            preset=SupervisionPreset.STRICT,
        )
        app.state.session_repository.save(sesion)

        datos = client.get(f"/api/v1/sessions/{sesion.id}").json()

        assert "similarity_threshold" in datos["modules"]["ai_voice"]
