"""El latido escribe solo sus columnas y el aviso de corte se marca una vez (AT-19)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from proctoring_api.adapters.outbound.supabase.participant_repository import (
    SupabaseParticipantRepository,
)
from proctoring_api.domain.participant import SupervisionClient

from tests.doubles import FakeSupabaseClient

AHORA = datetime(2026, 12, 11, 15, 0, tzinfo=UTC)


def fila(participant_id: str) -> dict[str, object]:
    return {
        "id": participant_id,
        "session_id": str(uuid4()),
        "student_id": str(uuid4()),
        "attempt": 1,
        "verification_status": "verified",
        "consent_at": AHORA.isoformat(),
        "submitted_at": "2026-12-11T14:59:00+00:00",
        "supervision_lost_at": None,
    }


def test_el_latido_va_a_su_tabla_y_no_toca_la_matricula() -> None:
    """session_participants está en Realtime: un latido ahí recargaría la sala del docente."""
    pid = str(uuid4())
    cliente = FakeSupabaseClient({"session_participants": [fila(pid)]})
    antes = dict(cliente.tables["session_participants"].rows[0])
    repo = SupabaseParticipantRepository(cliente)  # type: ignore[arg-type]

    for _ in range(2):
        repo.record_heartbeat(
            UUID(pid), AHORA, SupervisionClient.DESKTOP, clear_supervision_lost=False
        )

    assert cliente.tables["supervision_heartbeats"].rows == [
        {
            "participant_id": pid,
            "last_heartbeat_at": AHORA.isoformat(),
            "heartbeat_client": "desktop",
        }
    ]
    assert cliente.tables["session_participants"].rows == [antes]


def test_el_latido_limpia_el_corte_solo_si_se_pide() -> None:
    pid = str(uuid4())
    datos = fila(pid)
    datos["supervision_lost_at"] = AHORA.isoformat()
    cliente = FakeSupabaseClient({"session_participants": [datos]})
    repo = SupabaseParticipantRepository(cliente)  # type: ignore[arg-type]

    repo.record_heartbeat(UUID(pid), AHORA, SupervisionClient.DESKTOP, clear_supervision_lost=True)

    assert cliente.tables["session_participants"].rows[0]["supervision_lost_at"] is None


def test_el_corte_se_marca_una_sola_vez() -> None:
    pid = str(uuid4())
    cliente = FakeSupabaseClient({"session_participants": [fila(pid)]})
    repo = SupabaseParticipantRepository(cliente)  # type: ignore[arg-type]
    participante = UUID(pid)

    primera = repo.mark_supervision_lost(participante, AHORA)
    segunda = repo.mark_supervision_lost(participante, AHORA)

    assert primera is True
    assert segunda is False


def test_la_entidad_lee_las_columnas_del_latido() -> None:
    pid = str(uuid4())
    datos = fila(pid)
    # Como lo devuelve PostgREST al embeber la relación uno a uno.
    datos["supervision_heartbeats"] = {
        "last_heartbeat_at": AHORA.isoformat(),
        "heartbeat_client": "desktop_unverified",
    }
    cliente = FakeSupabaseClient({"session_participants": [datos]})
    repo = SupabaseParticipantRepository(cliente)  # type: ignore[arg-type]

    participante = repo.find_by_id(UUID(pid))

    assert participante is not None
    assert participante.last_heartbeat_at == AHORA
    assert participante.heartbeat_client is SupervisionClient.DESKTOP_UNVERIFIED
