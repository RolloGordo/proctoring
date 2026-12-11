"""Caso de uso: registrar un evento de proctoring."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from proctoring_api.application.ports.alert_repository import AlertRepository
from proctoring_api.application.ports.clock import Clock
from proctoring_api.application.ports.event_repository import EventRepository
from proctoring_api.application.ports.exam_session_repository import ExamSessionRepository
from proctoring_api.application.ports.job_queue import JobQueue
from proctoring_api.application.ports.participant_repository import ParticipantRepository
from proctoring_api.application.ports.question_bank_repository import QuestionBankRepository
from proctoring_api.application.ports.question_repository import QuestionRepository
from proctoring_api.application.ports.risk_score_repository import RiskScoreRepository
from proctoring_api.application.risk_snapshot import save_risk_snapshot
from proctoring_api.domain.alert import (
    Alert,
    limit_reached_alert,
    should_alert,
    warnings_count,
)
from proctoring_api.domain.errors import AuthorizationError, InvalidEventError
from proctoring_api.domain.event import SERVER_ONLY_EVENTS, EventType, ProctoringEvent
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.severity import SEVERITY_RANK, Severity, default_severity
from proctoring_api.domain.user import AuthenticatedUser

#: Margen que se le concede al reloj del cliente.
#:
#: El `started_at` lo pone la maquina del estudiante, que puede ir desajustada unos
#: minutos. Un evento del pasado se acepta siempre (puede venir de un reintento tras
#: quedarse sin red), pero uno del futuro mas alla de este margen esta mal si o si y
#: romperia el orden cronologico de la evidencia, que es justo lo que el docente
#: revisa.
FUTURE_TOLERANCE = timedelta(minutes=5)

#: Cuanto se recuerda que vigila un examen.
#:
#: Saberlo cuesta dos consultas (la sesion y sus modulos), y llegan varias senales
#: por minuto por estudiante. Lo que vigila un examen deja de poder cambiarse en
#: cuanto entra alguien (ver `UpdateExamSession`), que es justo cuando empiezan a
#: llegar senales, asi que un minuto de memoria no deja pasar nada que no deba.
SESSION_CACHE_TTL = timedelta(seconds=60)


@dataclass(frozen=True, slots=True)
class RegisterEventInput:
    """Datos de entrada, ya con los tipos correctos.

    Es un DTO del dominio de la aplicacion: no sabe nada de HTTP ni de Pydantic.
    """

    session_id: UUID
    student_id: UUID
    event_type: EventType
    started_at: datetime
    question_id: UUID | None = None
    duration_ms: int = 0
    metadata: Mapping[str, Any] = field(default_factory=dict)
    evidence_path: str | None = None


#: Cuanto se recuerda que alguien esta matriculado antes de volver a mirar.
MATRICULA_VIGENTE = timedelta(minutes=5)
#: Tope de matriculas recordadas: con mas, se olvidan todas y se vuelve a mirar.
MATRICULAS_EN_MEMORIA = 20_000


@dataclass(frozen=True, slots=True)
class RegisterEventOutput:
    """Lo que el cliente necesita saber: que se guardo y con que severidad."""

    id: UUID
    severity: Severity
    #: Advertencias que lleva el estudiante en este examen, si el examen tiene
    #: tope. La app se lo muestra («Advertencia 3 de 5»): saber que se le
    #: observa ya cambia la conducta (efecto Hawthorne, reunion del 14/11).
    warnings: int | None = None
    warning_limit: int | None = None


class RegisterEvent:
    """Autoriza, valida, persiste y, si hace falta, encola el analisis de audio."""

    def __init__(
        self,
        events: EventRepository,
        job_queue: JobQueue,
        clock: Clock,
        alerts: AlertRepository,
        questions: QuestionRepository | None = None,
        banks: QuestionBankRepository | None = None,
        sessions: ExamSessionRepository | None = None,
        participants: ParticipantRepository | None = None,
        risk_scores: RiskScoreRepository | None = None,
    ) -> None:
        self._events = events
        # La foto del riesgo se actualiza con cada alerta (SPEC-009 CA-1).
        self._risk_scores = risk_scores
        self._job_queue = job_queue
        self._clock = clock
        self._alerts = alerts
        # `None` significa que no hay banco de preguntas con el que comprobar
        # (modo memoria en desarrollo). La composicion lo decide en main.py.
        self._questions = questions
        # Hace falta para las preguntas que vienen de un banco: esas no tienen
        # sesion propia, y decidir si valen para este examen es mirar si el
        # banco esta asociado a el.
        self._banks = banks
        # Para descartar las senales de lo que el docente no activo. `None`
        # acepta todo, como antes de existir el preset `custom`.
        self._sessions = sessions
        self._session_cache: dict[UUID, tuple[datetime, ExamSession | None]] = {}
        # Para exigir que quien reporta este matriculado en ese examen (SEC-07).
        # `None` no comprueba, como en desarrollo sin base.
        self._participants = participants
        # Las matriculas ya vistas, para no consultar la base en cada senal: un
        # examen manda muchas y una matricula no desaparece a mitad.
        self._matriculados: dict[tuple[UUID, UUID], datetime] = {}

    def execute(
        self, data: RegisterEventInput, *, actor: AuthenticatedUser | None = None
    ) -> RegisterEventOutput:
        """Registra el evento y devuelve su id y su severidad inicial.

        `actor` es quien hace la peticion. Es `None` **solo** cuando la
        autenticacion esta desactivada, que la configuracion unicamente permite en
        desarrollo local (ver `Settings.auth_enabled`): con `None` no se comprueba
        nada.

        Raises:
            AuthorizationError: si el actor no puede registrar este evento.
            InvalidEventError: si el evento viola una regla de dominio.
            UnwatchedSignalError: si el examen no vigila ese tipo de senal.
        """
        if actor is not None:
            if data.event_type in SERVER_ONLY_EVENTS:
                raise InvalidEventError(
                    f"{data.event_type.value} lo registra el servidor, no un cliente"
                )
            self._authorize(data, actor)
            self._reject_if_not_enrolled(data.session_id, actor.id)

        self._reject_if_from_the_future(data.started_at)
        self._reject_if_not_watched(data.session_id, data.event_type)
        self._reject_if_question_is_from_another_session(data)

        event = ProctoringEvent.create(
            session_id=data.session_id,
            student_id=data.student_id,
            question_id=data.question_id,
            event_type=data.event_type,
            started_at=data.started_at,
            duration_ms=data.duration_ms,
            metadata=data.metadata,
            evidence_path=data.evidence_path,
        )

        self._events.save(event)

        severity = default_severity(event.event_type, event.duration_ms)

        # Guardar la alerta ES notificar al docente: la tabla `alerts` esta
        # publicada en Supabase Realtime, asi que la insercion llega sola a su
        # navegador (ADR-0007). Esto es lo que sostiene la meta de avisar en
        # menos de 5 s.
        advertencias: int | None = None
        tope: int | None = None
        if should_alert(severity) and self._raises_its_episode(event, severity):
            self._alerts.save(Alert.from_event(event, severity, self._clock.now()))
            advertencias, tope = self._contar_advertencias(event)
            save_risk_snapshot(
                self._events, self._risk_scores, self._clock, event.session_id, event.student_id
            )

        # El analisis de audio es lo caro: se encola y la peticion responde ya.
        # Solo despues de guardar, para que el worker siempre encuentre el evento.
        if event.needs_audio_analysis:
            self._job_queue.enqueue_audio_analysis(event.id)

        return RegisterEventOutput(
            id=event.id, severity=severity, warnings=advertencias, warning_limit=tope
        )

    def _raises_its_episode(self, event: ProctoringEvent, severity: Severity) -> bool:
        """Si este informe sube la severidad de su episodio.

        Una condicion larga se informa varias veces con el mismo `episode_id`
        (ver `ProctoringEvent.episode_id`). Al docente se le avisa **una vez por
        nivel**: al cruzar a media y al cruzar a alta, no en cada informe. Sin
        esto, una ausencia de tres minutos serian una docena de alertas y
        agotaria sola el tope de advertencias del examen.

        Un evento sin episodio avisa siempre, como antes.
        """
        episode = event.episode_id
        if episode is None:
            return True
        previous = (
            default_severity(e.event_type, e.duration_ms)
            for e in self._events.list_by_episode(event.session_id, event.student_id, episode)
            if e.id != event.id and e.event_type is event.event_type
        )
        return all(SEVERITY_RANK[s] < SEVERITY_RANK[severity] for s in previous)

    def _contar_advertencias(self, event: ProctoringEvent) -> tuple[int | None, int | None]:
        """Cuenta las advertencias y, justo al llegar al tope, avisa al docente.

        Solo al llegar, no en cada una de las siguientes: un aviso por senal
        despues del tope es ruido. **No cierra el examen**: el sistema es un
        auditor y la decision es del docente.
        """
        sesion = self._session(event.session_id)
        tope = sesion.suspicious_activity_limit if sesion is not None else None
        if tope is None:
            return None, None
        advertencias = warnings_count(
            self._alerts.list_by_session(event.session_id, event.student_id)
        )
        if advertencias == tope:
            self._alerts.save(limit_reached_alert(event, tope, self._clock.now()))
        return advertencias, tope

    @staticmethod
    def _authorize(data: RegisterEventInput, actor: AuthenticatedUser) -> None:
        """Solo el propio estudiante puede reportar eventos sobre si mismo.

        Esta comprobacion **no la cubre la base de datos**. RLS si la hace para
        escrituras directas desde el cliente, pero la API escribe con la service
        role key y omite RLS por completo. Si esto no estuviera aqui, cualquiera
        con un token valido podria fabricar evidencia contra otro estudiante, y
        esa evidencia termina delante de un docente que decide sobre una nota.
        """
        if actor.is_teacher:
            raise AuthorizationError(
                "Un docente no registra eventos de proctoring: los reporta el "
                "cliente del estudiante"
            )

        if actor.id != data.student_id:
            raise AuthorizationError("No puedes registrar eventos a nombre de otro estudiante")

    def _reject_if_not_enrolled(self, session_id: UUID, student_id: UUID) -> None:
        """Solo reporta senales quien esta matriculado en ese examen (SEC-07).

        Antes bastaba con ser estudiante y saber el id de un examen: un
        estudiante de otro curso, o alguien recien registrado, podia llenar de
        alertas falsas la pantalla de un docente ajeno mientras sus alumnos
        rendian. Las senales siguen siendo solo suyas (`_authorize`), pero ya no
        de cualquier examen.
        """
        if self._participants is None:
            return
        clave = (session_id, student_id)
        visto = self._matriculados.get(clave)
        if visto is not None and self._clock.now() - visto < MATRICULA_VIGENTE:
            return
        participante = self._participants.find(session_id, student_id)
        if participante is None or participante.consent_at is None:
            raise AuthorizationError("No estas matriculado en este examen")
        if len(self._matriculados) > MATRICULAS_EN_MEMORIA:
            self._matriculados.clear()
        self._matriculados[clave] = self._clock.now()

    def _reject_if_not_watched(self, session_id: UUID, event_type: EventType) -> None:
        """Descarta la senal de un modulo que el docente apago.

        La app de escritorio vigila la ventana, los monitores y los programas
        sin saber que eligio el docente. Si el examen es personalizado y no
        incluye eso, aqui se para: lo que no se le dijo al estudiante que se iba
        a vigilar no puede acabar en su expediente.

        Una sesion que no se encuentra no se bloquea: de eso ya se ocupan la
        autorizacion y la clave ajena de `events`, y perder una senal valida por
        un fallo de lectura seria peor.

        Raises:
            UnwatchedSignalError: si el examen no vigila ese tipo de senal.
        """
        sesion = self._session(session_id)
        if sesion is not None:
            sesion.ensure_watches(event_type)

    def _session(self, session_id: UUID) -> ExamSession | None:
        if self._sessions is None:
            return None
        ahora = self._clock.now()
        guardada = self._session_cache.get(session_id)
        if guardada is not None and guardada[0] > ahora:
            return guardada[1]
        sesion = self._sessions.find_by_id(session_id)
        self._session_cache[session_id] = (ahora + SESSION_CACHE_TTL, sesion)
        return sesion

    def _reject_if_question_is_from_another_session(self, data: RegisterEventInput) -> None:
        """La pregunta tiene que ser de esta sesion.

        Si no se comprueba, un cliente puede mandar el `question_id` de otro
        examen y el servicio de IA acabaria comparando la transcripcion del
        estudiante con el enunciado equivocado. La similitud saldria mal y la
        deteccion de IA por voz daria un resultado sin sentido, que es justo lo
        que el proyecto mide como falso positivo.

        **Una pregunta de banco no tiene sesion.** Esto se escribio antes de que
        existieran los bancos y daba por hecho que toda pregunta trae
        `session_id`, asi que un examen armado desde un banco rechazaba *todas*
        sus senales de camara con "la pregunta no existe": el docente se quedaba
        sin una sola alerta y sin una sola captura, y nada lo decia.
        """
        if data.question_id is None or self._questions is None:
            return

        owner = self._questions.find_owner(data.question_id)
        if owner is None:
            raise InvalidEventError(f"La pregunta {data.question_id} no existe")

        if owner.session_id is not None:
            if owner.session_id != data.session_id:
                raise InvalidEventError(
                    f"La pregunta {data.question_id} no pertenece a la sesion {data.session_id}"
                )
            return

        if owner.bank_id is None or self._banks is None:
            # Sin banco con el que comparar no se puede afirmar que venga de otra
            # sesion. Ante la duda no se bloquea: perder una senal observada es
            # peor que aceptarla con el contexto incompleto.
            return

        bancos = {banco.id for banco in self._banks.list_session_banks(data.session_id)}
        if owner.bank_id not in bancos:
            raise InvalidEventError(
                f"La pregunta {data.question_id} viene de un banco que no esta "
                f"asociado a la sesion {data.session_id}"
            )

    def _reject_if_from_the_future(self, started_at: datetime) -> None:
        if started_at.tzinfo is None or started_at.utcoffset() is None:
            # Lo valida tambien la entidad; aqui se comprueba antes porque sin
            # zona horaria no se puede comparar con el reloj.
            raise InvalidEventError(
                "started_at debe traer zona horaria; usa ISO-8601 en UTC, "
                "por ejemplo 2026-10-03T14:21:05.120Z"
            )

        limit = self._clock.now() + FUTURE_TOLERANCE
        if started_at > limit:
            raise InvalidEventError(
                f"started_at esta en el futuro (mas de {int(FUTURE_TOLERANCE.total_seconds())} s "
                "por delante del servidor); revisa el reloj del equipo"
            )
