"""Latido de la app de escritorio y aviso cuando se corta (hallazgos AT-19 y AT-20).

Antes el servidor no esperaba nada de la supervisión: un cliente que bloqueaba
lo que mandaba la app (AT-19) o que rendía en un navegador fingiendo ser la app
(AT-20) no se distinguía de un estudiante sin señales. Ahora el proceso
principal de la app late cada 30 s y, si deja de latir mientras el estudiante
puede rendir, la API registra un `supervision_lost` y el docente recibe la
alerta como cualquier otra.

**Nadie tiene que preguntar por el reloj.** El corte se comprueba cuando el
estudiante guarda respuestas (justo lo que hace quien rinde sin supervisión) y
cuando el docente mira su sala de espera o la sesión en vivo. Cada corte avisa
una sola vez, aunque haya varias réplicas de la API.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from uuid import UUID

from proctoring_api.application.ports.clock import Clock
from proctoring_api.application.ports.desktop_attestation import DesktopAttestation
from proctoring_api.application.ports.participant_repository import ParticipantRepository
from proctoring_api.application.use_cases.register_event import RegisterEvent, RegisterEventInput
from proctoring_api.domain.errors import AuthorizationError, DomainError
from proctoring_api.domain.event import EventType
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.participant import SessionParticipant, SupervisionClient
from proctoring_api.domain.user import AuthenticatedUser


class InvalidDesktopSignatureError(AuthorizationError):
    """El latido no trae una firma válida de la app de escritorio."""


class RecordHeartbeat:
    """Guarda el latido de la app de escritorio de un estudiante."""

    def __init__(
        self,
        participants: ParticipantRepository,
        clock: Clock,
        attestation: DesktopAttestation,
        dev_student_id: UUID,
    ) -> None:
        self._participants = participants
        self._clock = clock
        self._attestation = attestation
        self._dev_student_id = dev_student_id

    def execute(
        self,
        session_id: UUID,
        signature: str | None,
        *,
        actor: AuthenticatedUser | None = None,
    ) -> SupervisionClient:
        """Raises:
        AuthorizationError: si lo manda un docente o alguien no matriculado.
        InvalidDesktopSignatureError: si la API exige firma y no es válida. El
            latido no se guarda, así que al rato salta el aviso de corte.
        """
        if actor is not None and actor.is_teacher:
            raise AuthorizationError("El latido lo manda la app del estudiante")
        estudiante = actor.id if actor is not None else self._dev_student_id
        participante = self._participants.find(session_id, estudiante)
        if participante is None:
            raise AuthorizationError("No estas matriculado en este examen")

        ahora = self._clock.now()
        valida = self._attestation.verify(
            signature, session_id=session_id, student_id=estudiante, now=ahora
        )
        if self._attestation.enforced and not valida:
            raise InvalidDesktopSignatureError(
                "El latido no viene de la aplicación de escritorio oficial"
            )
        cliente = SupervisionClient.DESKTOP if valida else SupervisionClient.DESKTOP_UNVERIFIED
        if participante.submitted_at is None:
            self._participants.record_heartbeat(
                participante.id,
                ahora,
                cliente,
                clear_supervision_lost=participante.supervision_lost_at is not None,
            )
        return cliente


class SupervisionWatch:
    """Detecta los cortes de supervisión y avisa al docente."""

    def __init__(
        self,
        participants: ParticipantRepository,
        clock: Clock,
        register_event: RegisterEvent,
        *,
        required: bool,
    ) -> None:
        self._participants = participants
        self._clock = clock
        self._register_event = register_event
        #: Apagado, solo se guardan los latidos. Se enciende cuando todos los
        #: estudiantes tienen una app que late: con una versión vieja, todos
        #: saltarían como «sin supervisión».
        self._required = required

    def check(
        self, session: ExamSession | None, participants: Sequence[SessionParticipant]
    ) -> list[SessionParticipant]:
        """Avisa de cada corte nuevo y devuelve los participantes actualizados."""
        if not self._required or session is None or not session.watches(EventType.SUPERVISION_LOST):
            return list(participants)
        ahora = self._clock.now()
        resultado: list[SessionParticipant] = []
        for participante in participants:
            motivo = participante.supervision_gap(ahora)
            if motivo is not None and self._participants.mark_supervision_lost(
                participante.id, ahora
            ):
                self._avisar(participante, motivo)
                participante = replace(participante, supervision_lost_at=ahora)
            resultado.append(participante)
        return resultado

    def _avisar(self, participante: SessionParticipant, motivo: str) -> None:
        desde = (
            participante.last_heartbeat_at
            or participante.verified_at
            or participante.consent_at
            or self._clock.now()
        )
        try:
            self._register_event.execute(
                RegisterEventInput(
                    session_id=participante.session_id,
                    student_id=participante.student_id,
                    event_type=EventType.SUPERVISION_LOST,
                    started_at=desde,
                    duration_ms=max(0, int((self._clock.now() - desde).total_seconds() * 1000)),
                    metadata={
                        "reason": motivo,
                        "client": (
                            participante.heartbeat_client.value
                            if participante.heartbeat_client is not None
                            else None
                        ),
                    },
                ),
                actor=None,
            )
        except DomainError:
            # El aviso es un extra: si no se puede registrar, la operación que lo
            # disparó (guardar respuestas, mirar la sala) tiene que seguir.
            return
