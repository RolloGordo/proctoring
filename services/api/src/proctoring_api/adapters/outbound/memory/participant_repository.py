"""Repositorio de matrículas en memoria."""

from __future__ import annotations

import threading
from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime
from uuid import UUID

from proctoring_api.domain.participant import SessionParticipant, SupervisionClient


class InMemoryParticipantRepository:
    """Implementacion de `ParticipantRepository` sobre un diccionario."""

    def __init__(self, participants: Sequence[SessionParticipant] = ()) -> None:
        #: (session_id, student_id) -> matricula. Un estudiante tiene una sola
        #: matricula activa por sesion; los reintentos se modelan con `attempt`.
        self._participants: dict[tuple[UUID, UUID], SessionParticipant] = {
            (p.session_id, p.student_id): p for p in participants
        }
        self._lock = threading.Lock()

    def save(self, participant: SessionParticipant) -> None:
        clave = (participant.session_id, participant.student_id)
        with self._lock:
            previo = self._participants.get(clave)
            # Igual que en Supabase: `save` no toca las columnas del latido.
            if previo is not None:
                participant = replace(
                    participant,
                    last_heartbeat_at=previo.last_heartbeat_at,
                    heartbeat_client=previo.heartbeat_client,
                    supervision_lost_at=previo.supervision_lost_at,
                )
            else:
                participant = replace(
                    participant,
                    last_heartbeat_at=None,
                    heartbeat_client=None,
                    supervision_lost_at=None,
                )
            self._participants[clave] = participant

    def record_heartbeat(
        self,
        participant_id: UUID,
        moment: datetime,
        client: SupervisionClient,
        *,
        clear_supervision_lost: bool,
    ) -> None:
        with self._lock:
            for clave, p in self._participants.items():
                if p.id == participant_id:
                    latido = p.heartbeat(moment, client)
                    if not clear_supervision_lost:
                        latido = replace(latido, supervision_lost_at=p.supervision_lost_at)
                    self._participants[clave] = latido
                    return

    def mark_supervision_lost(self, participant_id: UUID, moment: datetime) -> bool:
        with self._lock:
            for clave, p in self._participants.items():
                if p.id == participant_id:
                    if p.supervision_lost_at is not None:
                        return False
                    self._participants[clave] = p.supervision_lost(moment)
                    return True
        return False

    def find(self, session_id: UUID, student_id: UUID) -> SessionParticipant | None:
        with self._lock:
            return self._participants.get((session_id, student_id))

    def find_by_id(self, participant_id: UUID) -> SessionParticipant | None:
        with self._lock:
            return next((p for p in self._participants.values() if p.id == participant_id), None)

    def list_by_student(self, student_id: UUID) -> Sequence[SessionParticipant]:
        with self._lock:
            snapshot = list(self._participants.values())

        return [p for p in snapshot if p.student_id == student_id]

    def list_by_session(self, session_id: UUID) -> Sequence[SessionParticipant]:
        with self._lock:
            snapshot = list(self._participants.values())

        de_la_sesion = [p for p in snapshot if p.session_id == session_id]
        # Por hora de consentimiento: el docente ve llegar a la gente en orden.
        return sorted(de_la_sesion, key=lambda p: (p.consent_at is None, p.consent_at))

    def clear(self) -> None:
        """Vacia el repositorio. Solo para pruebas."""
        with self._lock:
            self._participants.clear()
