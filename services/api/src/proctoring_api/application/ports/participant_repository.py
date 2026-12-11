"""Puerto de matrícula de estudiantes en una sesión de examen."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol
from uuid import UUID

from proctoring_api.domain.participant import SessionParticipant, SupervisionClient


class ParticipantRepository(Protocol):
    """Guarda y recupera quién está matriculado en cada examen.

    `find` es la consulta más caliente del sistema: se hace en cada lectura de
    preguntas y en cada entrega, así que quien lo implemente debería cachear o
    apoyarse en el índice `(session_id, student_id, attempt)`.
    """

    def save(self, participant: SessionParticipant) -> None:
        """Crea o actualiza la matrícula.

        **No toca** el latido (`last_heartbeat_at`, `heartbeat_client`,
        `supervision_lost_at`): esos los escriben solo `record_heartbeat` y
        `mark_supervision_lost`. Si `save` los escribiera, un latido que llega
        mientras el estudiante entrega podría devolver la fila a «sin entregar»,
        o una entrega podría borrar el latido.
        """
        ...

    def record_heartbeat(
        self,
        participant_id: UUID,
        moment: datetime,
        client: SupervisionClient,
        *,
        clear_supervision_lost: bool,
    ) -> None:
        """Guarda el latido y, si se pide, limpia el aviso de supervisión cortada.

        El latido no va en `session_participants` (publicada en Realtime): cada
        latido recargaría la sala del docente. Solo se toca esa tabla para
        limpiar un corte, que es raro.
        """
        ...

    def mark_supervision_lost(self, participant_id: UUID, moment: datetime) -> bool:
        """Marca que se avisó del corte. `False` si ya estaba marcado (otra réplica
        se adelantó): así cada corte avisa una sola vez."""
        ...

    def find(self, session_id: UUID, student_id: UUID) -> SessionParticipant | None:
        """La matrícula de ese estudiante en esa sesión, o `None` si no existe."""
        ...

    def find_by_id(self, participant_id: UUID) -> SessionParticipant | None:
        """La matricula por su id, o `None`. Lo necesita el servicio de IA: por la
        cola de verificacion facial viaja el `participant_id`."""
        ...

    def list_by_student(self, student_id: UUID) -> Sequence[SessionParticipant]:
        """Todas las matriculas de un estudiante, en cualquier sesion.

        Es el panel del estudiante: a que examenes entro y en que estado esta
        cada uno.
        """
        ...

    def list_by_session(self, session_id: UUID) -> Sequence[SessionParticipant]:
        """Participantes de una sesión. Es la sala de espera del docente."""
        ...
