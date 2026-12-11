"""Sesion de examen: lo que el docente crea y el estudiante rinde.

Los enums reproducen exactamente los de PostgreSQL
(`supabase/migrations/20261003120000_initial_schema.sql`). Hay una prueba que lo
comprueba leyendo el SQL, asi que si divergen se nota en el pull request que los
separe y no en la demo.
"""

from __future__ import annotations

import secrets
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from proctoring_api.domain.errors import DomainError, InvalidEventError
from proctoring_api.domain.event import EventType

MAX_TITLE_LENGTH = 200
#: Un título necesita al menos tres letras o números: «...» o «-» no dicen qué examen es.
MIN_TITLE_MEANINGFUL_CHARS = 3
#: Cinco horas: más que cualquier examen de la UPAO (los finales duran dos o tres).
MAX_DURATION_MINUTES = 300
#: La tolerancia de ingreso es para quien llega tarde, no una segunda ventana del examen.
MAX_ENTRY_TOLERANCE_MINUTES = 60
#: Margen para «empezar ahora»: lo que tarda el docente en llenar el formulario.
PAST_START_GRACE = timedelta(minutes=5)
#: Mas alla de esto el tope deja de significar algo.
MAX_SUSPICIOUS_ACTIVITY_LIMIT = 100
MAX_DESCRIPTION_LENGTH = 2000

#: Nota maxima por defecto. En Peru se califica sobre 20.
DEFAULT_MAX_SCORE = Decimal(20)
#: Tope de la escala. Mas que esto suele ser un error de tecleo.
HIGHEST_MAX_SCORE = Decimal(100)


class InvalidExamSessionError(DomainError):
    """Una sesion de examen no cumple las reglas del dominio."""


class UnwatchedSignalError(InvalidEventError):
    """Llega una senal de algo que el docente decidio no vigilar.

    Es un `InvalidEventError` a proposito: el cliente la recibe como un 4xx y
    la descarta, que es lo correcto. Reintentarla no la volveria valida.
    """


class SessionStatus(StrEnum):
    """Estado de la sesion. Igual que el enum `session_status` de PostgreSQL."""

    DRAFT = "draft"
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"
    #: El docente lo retiro. No se borra la fila: los eventos, las alertas y las
    #: respuestas son evidencia, y un examen cancelado sigue teniendo historia.
    CANCELLED = "cancelled"


class EntryState(StrEnum):
    """En que punto esta la ventana de ingreso de un examen."""

    #: Todavia no empieza. El estudiante tiene que volver mas tarde.
    NOT_STARTED = "not_started"
    #: Se puede entrar ahora.
    OPEN = "open"
    #: Paso la tolerancia de ingreso, o el examen ya termino.
    CLOSED = "closed"
    #: El docente lo cancelo. Separado de `CLOSED` porque al estudiante hay que
    #: decirle algo distinto: no llego tarde, el examen ya no existe.
    CANCELLED = "cancelled"


class SupervisionPreset(StrEnum):
    """Nivel de supervision. Igual que `supervision_preset` de PostgreSQL."""

    BASIC = "basic"
    STANDARD = "standard"
    STRICT = "strict"
    CUSTOM = "custom"


class SupervisionModule(StrEnum):
    """Modulos de deteccion. Igual que `supervision_module` de PostgreSQL."""

    FACE_VERIFICATION = "face_verification"
    FACE_REVERIFICATION = "face_reverification"
    FOCUS_LOSS = "focus_loss"
    COPY_PASTE_BLOCK = "copy_paste_block"
    MULTI_MONITOR = "multi_monitor"
    GAZE = "gaze"
    EXTRA_PERSON = "extra_person"
    OBJECTS = "objects"
    EXTERNAL_VOICES = "external_voices"
    AI_VOICE = "ai_voice"
    LIVE_MONITORING = "live_monitoring"
    SCREEN_CAPTURE = "screen_capture"


#: Que modulos activa cada preset.
#:
#: La progresion no es arbitraria: cada escalon anade vigilancia a cambio de
#: coste computacional en la maquina del estudiante y de riesgo de falsos
#: positivos. `basic` es lo minimo defendible (saber quien es y si se fue de la
#: ventana); `strict` incluye el diferencial del proyecto y el monitoreo en vivo,
#: que es el modulo mas caro de todos.
PRESET_MODULES: dict[SupervisionPreset, frozenset[SupervisionModule]] = {
    SupervisionPreset.BASIC: frozenset(
        {
            SupervisionModule.FACE_VERIFICATION,
            SupervisionModule.FOCUS_LOSS,
        }
    ),
    SupervisionPreset.STANDARD: frozenset(
        {
            SupervisionModule.FACE_VERIFICATION,
            SupervisionModule.FOCUS_LOSS,
            SupervisionModule.COPY_PASTE_BLOCK,
            SupervisionModule.MULTI_MONITOR,
            SupervisionModule.GAZE,
            SupervisionModule.EXTRA_PERSON,
            SupervisionModule.OBJECTS,
        }
    ),
    SupervisionPreset.STRICT: frozenset(
        {
            SupervisionModule.FACE_VERIFICATION,
            SupervisionModule.FACE_REVERIFICATION,
            SupervisionModule.FOCUS_LOSS,
            SupervisionModule.COPY_PASTE_BLOCK,
            SupervisionModule.MULTI_MONITOR,
            SupervisionModule.GAZE,
            SupervisionModule.EXTRA_PERSON,
            SupervisionModule.OBJECTS,
            SupervisionModule.EXTERNAL_VOICES,
            SupervisionModule.AI_VOICE,
            SupervisionModule.SCREEN_CAPTURE,
            SupervisionModule.LIVE_MONITORING,
        }
    ),
    #: `custom` no activa nada por si mismo: el docente elige modulo a modulo.
    SupervisionPreset.CUSTOM: frozenset(),
}


#: Que modulo cubre cada senal.
#:
#: Es lo que permite que el preset `custom` cumpla lo que dice: si el docente
#: apaga los monitores adicionales, un `extra_display` no se registra. Una senal
#: con varios modulos se acepta si cualquiera de ellos esta activo (la voz la
#: detecta el mismo detector para `ai_voice` y para `external_voices`).
#:
#: `face_absent` va con `gaze` porque lo detecta el mismo modelo sobre el mismo
#: fotograma: no hay un modulo propio para el rostro ausente.
EVENT_MODULES: dict[EventType, frozenset[SupervisionModule]] = {
    EventType.FOCUS_LOST: frozenset({SupervisionModule.FOCUS_LOSS}),
    EventType.COPY_ATTEMPT: frozenset({SupervisionModule.COPY_PASTE_BLOCK}),
    EventType.GAZE_AWAY: frozenset({SupervisionModule.GAZE}),
    EventType.FACE_ABSENT: frozenset({SupervisionModule.GAZE}),
    EventType.EXTRA_PERSON: frozenset({SupervisionModule.EXTRA_PERSON}),
    EventType.EXTRA_DISPLAY: frozenset({SupervisionModule.MULTI_MONITOR}),
    EventType.SUSPICIOUS_PROCESS: frozenset({SupervisionModule.SCREEN_CAPTURE}),
    EventType.SCREEN_SHARE: frozenset({SupervisionModule.SCREEN_CAPTURE}),
    EventType.SPEECH_DETECTED: frozenset(
        {SupervisionModule.AI_VOICE, SupervisionModule.EXTERNAL_VOICES}
    ),
    EventType.PROHIBITED_OBJECT: frozenset({SupervisionModule.OBJECTS}),
    # El encuadre (hombros y brazos a la vista) lo comprueban los mismos
    # modulos que dejan de servir si la camara solo ve la cara.
    EventType.FRAMING_LOST: frozenset({SupervisionModule.GAZE, SupervisionModule.OBJECTS}),
    EventType.IDENTITY_CHECK: frozenset(
        {SupervisionModule.FACE_VERIFICATION, SupervisionModule.FACE_REVERIFICATION}
    ),
    # El latido lo manda la misma app que vigila la ventana, los monitores y los
    # programas: si alguno de esos modulos esta activo, se espera el latido.
    EventType.SUPERVISION_LOST: frozenset(
        {
            SupervisionModule.FOCUS_LOSS,
            SupervisionModule.COPY_PASTE_BLOCK,
            SupervisionModule.MULTI_MONITOR,
            SupervisionModule.SCREEN_CAPTURE,
        }
    ),
}


#: Lo que la app de escritorio vigila por su cuenta en los presets.
#:
#: El proceso principal de Electron reporta el foco, los monitores, los procesos
#: y los atajos de copiar sin mirar el preset, y en `basic`, `standard` y
#: `strict` esas senales se registran todas: es como funcionaba antes de existir
#: `custom` y nada deja de detectarse. Pero el estudiante tiene que saberlo, asi
#: que entran en `watched_modules` aunque el preset no los active.
DESKTOP_MODULES: frozenset[SupervisionModule] = frozenset(
    {
        SupervisionModule.FOCUS_LOSS,
        SupervisionModule.COPY_PASTE_BLOCK,
        SupervisionModule.MULTI_MONITOR,
        SupervisionModule.SCREEN_CAPTURE,
    }
)


#: Umbrales que decide **el servidor** y que el cliente no usa (hallazgo AT-32).
#:
#: Se le mandaban al estudiante junto con los demás y le decían, por ejemplo, con
#: qué similitud su voz cuenta como consulta a una IA. Los que el cliente sí
#: necesita (los de la cámara: mirada, objetos, rostro) siguen yendo, porque la
#: detección corre en su equipo y sin video continuo no puede correr en otro
#: lado: es un riesgo aceptado y documentado en ADR-0012.
SERVER_ONLY_SETTINGS: dict[SupervisionModule, frozenset[str]] = {
    SupervisionModule.FACE_VERIFICATION: frozenset({"similarity_threshold"}),
    SupervisionModule.FACE_REVERIFICATION: frozenset({"interval_minutes"}),
    SupervisionModule.AI_VOICE: frozenset({"similarity_threshold", "synthetic_threshold"}),
    SupervisionModule.EXTERNAL_VOICES: frozenset({"min_speakers"}),
    SupervisionModule.MULTI_MONITOR: frozenset({"max_displays"}),
    SupervisionModule.SCREEN_CAPTURE: frozenset({"scan_interval_ms"}),
}


def client_module_settings(
    modules: Mapping[SupervisionModule, Mapping[str, Any]],
) -> dict[SupervisionModule, dict[str, Any]]:
    """Los módulos como los ve el estudiante: sin los umbrales que solo usa el servidor."""
    return {
        module: {
            clave: valor
            for clave, valor in settings.items()
            if clave not in SERVER_ONLY_SETTINGS.get(module, frozenset())
        }
        for module, settings in modules.items()
    }


#: Modulos que no tienen sentido sin otro.
#:
#: Reverificar es comparar con el rostro de referencia que deja la verificacion
#: inicial: sin ella no hay con que comparar.
MODULE_REQUIRES: dict[SupervisionModule, SupervisionModule] = {
    SupervisionModule.FACE_REVERIFICATION: SupervisionModule.FACE_VERIFICATION,
}


#: Umbrales por defecto de cada modulo, que van a `session_modules.settings`.
#:
#: Son el mismo contrato que usan la app de escritorio y el spike de vision para
#: decidir cuando emitir un evento. Vivir aqui, en un solo sitio, es lo que
#: permite calibrarlos con datos sin tocar tres clientes. Los valores son un
#: punto de partida razonado, no medido: la meta de accuracy >= 80 % y FPR < 20 %
#: se alcanza ajustandolos.
DEFAULT_MODULE_SETTINGS: dict[SupervisionModule, dict[str, Any]] = {
    SupervisionModule.FOCUS_LOSS: {"min_duration_ms": 5000},
    SupervisionModule.GAZE: {"yaw_degrees": 25, "min_duration_ms": 3000},
    SupervisionModule.EXTRA_PERSON: {"min_faces": 2},
    # SFace (motor de producción): ver DEFAULT_SIMILARITY_THRESHOLD en identity.py.
    SupervisionModule.FACE_VERIFICATION: {"similarity_threshold": 0.363},
    SupervisionModule.FACE_REVERIFICATION: {"interval_minutes": 10},
    SupervisionModule.MULTI_MONITOR: {"max_displays": 1},
    SupervisionModule.AI_VOICE: {"similarity_threshold": 0.6, "synthetic_threshold": 0.5},
    SupervisionModule.EXTERNAL_VOICES: {"min_speakers": 2},
    SupervisionModule.SCREEN_CAPTURE: {"scan_interval_ms": 10000},
    SupervisionModule.OBJECTS: {"min_duration_ms": 500, "score_threshold": 0.55},
    SupervisionModule.COPY_PASTE_BLOCK: {},
    # Dos fotogramas por segundo a 480 px. Subirlo cuesta en tres sitios a la
    # vez (la CPU del estudiante, la cuota de Realtime y la pantalla del
    # docente), asi que el valor por defecto es el minimo util.
    #
    # Eran 320 px a 1 fps, y el minimo util estaba mal calculado: en el primer
    # examen real la vista del docente no servia para reconocer a nadie, que es
    # para lo unico que esta. Un valor por debajo de lo que hace falta no es
    # prudente, es inservible.
    #
    # El cliente tiene estos mismos numeros por defecto, pero manda este: los
    # ajustes se escriben en `session_modules.settings` al crear la sesion, asi
    # que una sesion ya creada conserva los suyos.
    SupervisionModule.LIVE_MONITORING: {"fps": 2, "width": 480, "quality": 0.62},
}


#: Alfabeto del codigo de acceso.
#:
#: Sin 0/O ni 1/I/L: el estudiante lo teclea leyendolo de una pizarra o de un
#: chat, y confundir un cero con una o es la forma mas tonta de perder cinco
#: minutos al empezar un examen.
ACCESS_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
ACCESS_CODE_LENGTH = 6


def generate_access_code(length: int = ACCESS_CODE_LENGTH) -> str:
    """Codigo de acceso aleatorio y legible.

    Usa `secrets` y no `random`: un codigo adivinable dejaria entrar a un examen
    a quien no esta matriculado.
    """
    return "".join(secrets.choice(ACCESS_CODE_ALPHABET) for _ in range(length))


def modules_for(preset: SupervisionPreset) -> dict[SupervisionModule, dict[str, Any]]:
    """Modulos activos de un preset, con sus umbrales por defecto."""
    return {
        module: dict(DEFAULT_MODULE_SETTINGS.get(module, {}))
        for module in sorted(PRESET_MODULES[preset])
    }


@dataclass(frozen=True, slots=True)
class ExamSession:
    """Un examen programado por un docente."""

    id: UUID
    teacher_id: UUID
    title: str
    starts_at: datetime
    duration_minutes: int
    access_code: str
    course_id: UUID | None = None
    description: str | None = None
    entry_tolerance_minutes: int = 10
    preset: SupervisionPreset = SupervisionPreset.STANDARD
    status: SessionStatus = SessionStatus.DRAFT
    max_attempts: int = 1
    shuffle_questions: bool = True
    #: Cuantas preguntas recibe cada estudiante de las disponibles. `None` es
    #: "todas". Solo tiene efecto con bancos atados: un examen con preguntas
    #: propias las usa todas.
    question_pool_size: int | None = None
    shuffle_options: bool = True
    allow_back_navigation: bool = True
    #: Tope de actividades sospechosas por estudiante (reunion del 14/11). Cada
    #: senal que genera alerta cuenta como una advertencia; al llegar al tope el
    #: docente recibe una alerta alta y el semaforo pasa a rojo. **No cierra el
    #: examen**: el sistema es un auditor y la decision sigue siendo del docente.
    #: `None` es "sin tope".
    suspicious_activity_limit: int | None = None
    #: Si el codigo de acceso se guarda hasta la hora de inicio.
    #:
    #: Existe porque un codigo que el docente puede leer con dos dias de
    #: antelacion es un codigo que puede circular con dos dias de antelacion, y
    #: entonces entra a la sala quien no deberia. Con esto activado ni la API lo
    #: devuelve antes de empezar: ocultarlo solo en la pantalla no serviria de
    #: nada, porque viene en el JSON.
    reveal_code_at_start: bool = False
    #: Muestra la clave al estudiante solamente despues de entregar.
    show_answers_after_submission: bool = False
    #: Sobre cuanto se califica. Los puntos de las preguntas se reparten
    #: proporcionalmente sobre esta nota, asi que el docente puede poner 2 puntos
    #: a una pregunta y 1 a otra sin hacer cuentas para que sumen 20.
    max_score: Decimal = DEFAULT_MAX_SCORE
    cancelled_at: datetime | None = None
    modules: dict[SupervisionModule, dict[str, Any]] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        *,
        teacher_id: UUID,
        title: str,
        starts_at: datetime,
        duration_minutes: int,
        access_code: str | None = None,
        course_id: UUID | None = None,
        description: str | None = None,
        entry_tolerance_minutes: int = 10,
        preset: SupervisionPreset = SupervisionPreset.STANDARD,
        max_attempts: int = 1,
        shuffle_questions: bool = True,
        question_pool_size: int | None = None,
        shuffle_options: bool = True,
        allow_back_navigation: bool = True,
        reveal_code_at_start: bool = False,
        show_answers_after_submission: bool = False,
        suspicious_activity_limit: int | None = None,
        max_score: Decimal = DEFAULT_MAX_SCORE,
        modules: Mapping[SupervisionModule, Mapping[str, Any] | None] | None = None,
        session_id: UUID | None = None,
    ) -> ExamSession:
        """Crea una sesion validada.

        Raises:
            InvalidExamSessionError: si viola alguna regla del dominio.
        """
        clean_title = title.strip()
        if not clean_title:
            raise InvalidExamSessionError("El titulo no puede estar vacio")
        if len(clean_title) > MAX_TITLE_LENGTH:
            raise InvalidExamSessionError(f"El titulo supera los {MAX_TITLE_LENGTH} caracteres")
        if sum(c.isalnum() for c in clean_title) < MIN_TITLE_MEANINGFUL_CHARS:
            raise InvalidExamSessionError(
                f"El titulo debe tener al menos {MIN_TITLE_MEANINGFUL_CHARS} letras o numeros"
            )

        if description is not None:
            description = description.strip() or None
            if description is not None and len(description) > MAX_DESCRIPTION_LENGTH:
                raise InvalidExamSessionError(
                    f"La descripcion supera los {MAX_DESCRIPTION_LENGTH} caracteres"
                )

        if duration_minutes <= 0:
            raise InvalidExamSessionError("La duracion debe ser mayor que cero")
        if duration_minutes > MAX_DURATION_MINUTES:
            raise InvalidExamSessionError(
                f"La duracion no puede pasar de {MAX_DURATION_MINUTES} minutos (5 horas)"
            )
        if entry_tolerance_minutes < 0:
            raise InvalidExamSessionError("La tolerancia de ingreso no puede ser negativa")
        if entry_tolerance_minutes > MAX_ENTRY_TOLERANCE_MINUTES:
            raise InvalidExamSessionError(
                f"La tolerancia de ingreso no puede pasar de {MAX_ENTRY_TOLERANCE_MINUTES} minutos"
            )
        if entry_tolerance_minutes > duration_minutes:
            raise InvalidExamSessionError(
                "La tolerancia de ingreso no puede ser mayor que la duracion del examen"
            )
        if max_attempts <= 0:
            raise InvalidExamSessionError("El numero de intentos debe ser mayor que cero")
        if suspicious_activity_limit is not None and not (
            1 <= suspicious_activity_limit <= MAX_SUSPICIOUS_ACTIVITY_LIMIT
        ):
            raise InvalidExamSessionError(
                f"El tope de actividades sospechosas va de 1 a {MAX_SUSPICIOUS_ACTIVITY_LIMIT}"
            )
        _validate_max_score(max_score)

        if starts_at.tzinfo is None or starts_at.utcoffset() is None:
            raise InvalidExamSessionError("starts_at debe traer zona horaria; usa ISO-8601 en UTC")

        # Con `custom` el docente elige; con los demas, el preset manda. Permitir
        # un preset con modulos que no le corresponden dejaria `preset` mintiendo
        # sobre lo que la sesion hace de verdad.
        if preset is SupervisionPreset.CUSTOM:
            resolved = _custom_modules(modules or {})
        else:
            resolved = modules_for(preset)

        return cls(
            id=session_id if session_id is not None else uuid4(),
            teacher_id=teacher_id,
            title=clean_title,
            starts_at=starts_at,
            duration_minutes=duration_minutes,
            access_code=access_code or generate_access_code(),
            course_id=course_id,
            description=description,
            entry_tolerance_minutes=entry_tolerance_minutes,
            preset=preset,
            status=SessionStatus.SCHEDULED,
            max_attempts=max_attempts,
            shuffle_questions=shuffle_questions,
            question_pool_size=question_pool_size,
            shuffle_options=shuffle_options,
            allow_back_navigation=allow_back_navigation,
            reveal_code_at_start=reveal_code_at_start,
            show_answers_after_submission=show_answers_after_submission,
            suspicious_activity_limit=suspicious_activity_limit,
            max_score=max_score,
            modules=resolved,
        )

    def code_visible_at(self, moment: datetime) -> bool:
        """Si el codigo de acceso se puede mostrar en ese instante.

        Sin `reveal_code_at_start`, siempre: es como funcionaban los examenes
        antes de que existiera la opcion, y los ya creados siguen igual.
        """
        return not self.reveal_code_at_start or moment >= self.starts_at

    @property
    def ends_at(self) -> datetime:
        return self.starts_at + timedelta(minutes=self.duration_minutes)

    @property
    def watched_modules(self) -> frozenset[SupervisionModule]:
        """Todo lo que se va a registrar en este examen, para decirselo al estudiante.

        No es lo mismo que `modules`: `modules` es lo que el cliente enciende,
        con sus umbrales. En los presets, la app de escritorio vigila ademas la
        ventana, los monitores, los programas y el copiar (`DESKTOP_MODULES`), y
        un consentimiento que no lo nombra no es un consentimiento informado.
        """
        if self.preset is SupervisionPreset.CUSTOM:
            return frozenset(self.modules)
        return frozenset(self.modules) | DESKTOP_MODULES

    def watches(self, event_type: EventType) -> bool:
        """Si una senal de ese tipo se registra en este examen.

        Solo el preset `custom` descarta senales. En los demas se registran
        todas, como antes de que existiera: nada deja de detectarse en un
        examen ya configurado por cambiar esto.
        """
        if self.preset is not SupervisionPreset.CUSTOM:
            return True
        return bool(EVENT_MODULES.get(event_type, frozenset()) & self.watched_modules)

    def ensure_watches(self, event_type: EventType) -> None:
        """Rechaza una senal de algo que el docente decidio no vigilar.

        Raises:
            UnwatchedSignalError: si ningun modulo activo cubre esa senal.
        """
        if not self.watches(event_type):
            raise UnwatchedSignalError(
                f"Este examen no vigila {event_type.value}: el docente no activo ese modulo"
            )

    def entry_state_at(self, moment: datetime) -> EntryState:
        """En que punto esta la ventana de ingreso.

        Devuelve **tres** estados y no un booleano porque "todavia no empieza" y
        "ya cerro" se parecen desde dentro y no se parecen en nada para quien
        espera: a uno hay que decirle que vuelva, al otro que hable con su
        docente. Con un booleano, el estudiante que llegaba pronto recibia
        "el plazo esta cerrado", que es lo contrario de lo que pasaba.
        """
        # Lo primero, antes que el reloj: un examen cancelado no "todavia no
        # empieza" ni "ya cerro". Simplemente no va a haber examen.
        if self.is_cancelled:
            return EntryState.CANCELLED

        if moment < self.starts_at:
            return EntryState.NOT_STARTED

        limit = self.starts_at + timedelta(minutes=self.entry_tolerance_minutes)
        return EntryState.OPEN if moment <= min(limit, self.ends_at) else EntryState.CLOSED

    def accepts_entry_at(self, moment: datetime) -> bool:
        """Si un estudiante puede entrar en ese instante.

        Hay tolerancia al inicio porque llegar dos minutos tarde no deberia
        costar el examen, pero no se puede entrar una vez terminado.
        """
        return self.entry_state_at(moment) is EntryState.OPEN

    @property
    def is_cancelled(self) -> bool:
        return self.status is SessionStatus.CANCELLED

    def cancelled(self, moment: datetime) -> ExamSession:
        """El examen retirado por su docente.

        No borra nada: los eventos, las alertas y las respuestas de quien ya
        entro siguen ahi. Un examen cancelado es un examen con historia, no un
        examen que nunca existio.

        Raises:
            InvalidExamSessionError: si ya estaba cancelado. Cancelar dos veces
                moveria la fecha y perderia cuando se decidio de verdad.
        """
        if self.is_cancelled:
            raise InvalidExamSessionError("Este examen ya estaba cancelado")
        return replace(self, status=SessionStatus.CANCELLED, cancelled_at=moment)

    def with_changes(
        self,
        *,
        title: str | None = None,
        starts_at: datetime | None = None,
        duration_minutes: int | None = None,
        entry_tolerance_minutes: int | None = None,
        description: str | None = None,
        course_id: UUID | None = None,
        preset: SupervisionPreset | None = None,
        max_score: Decimal | None = None,
        question_pool_size: int | None = None,
        shuffle_questions: bool | None = None,
        shuffle_options: bool | None = None,
        allow_back_navigation: bool | None = None,
        reveal_code_at_start: bool | None = None,
        show_answers_after_submission: bool | None = None,
        suspicious_activity_limit: int | None = None,
        modules: Mapping[SupervisionModule, Mapping[str, Any]] | None = None,
        clear_description: bool = False,
        clear_course: bool = False,
        clear_pool_size: bool = False,
        clear_suspicious_activity_limit: bool = False,
    ) -> ExamSession:
        """El mismo examen con los campos que se cambian, revalidado.

        Lo que se omite no se toca. `None` significa "no lo cambies", que es lo
        que hace falta para un PATCH; para *borrar* un valor opcional estan los
        `clear_*`, porque si no no habria forma de quitar la descripcion de un
        examen que ya la tiene.

        Se revalida todo pasando por `create`, en vez de escribir los campos a
        mano: si editar saltara las validaciones, se podria llegar por la puerta
        de atras a un examen de duracion cero que `create` nunca habria aceptado.

        Raises:
            InvalidExamSessionError: si el resultado viola alguna regla, o si el
                examen esta cancelado.
        """
        if self.is_cancelled:
            raise InvalidExamSessionError("Un examen cancelado ya no se edita")

        nuevo_preset = preset if preset is not None else self.preset
        # Con `custom`, los modulos los eligio el docente: los nuevos si los
        # manda, y si no los que ya tenia. Con los demas, el preset los vuelve a
        # resolver: cambiar de `custom` a `strict` trae los de `strict`.
        if nuevo_preset is SupervisionPreset.CUSTOM:
            modulos = dict(modules) if modules is not None else self.modules
        elif modules is not None:
            raise InvalidExamSessionError(
                "Los modulos solo se eligen a mano con el preset 'custom'"
            )
        else:
            modulos = None

        return ExamSession.create(
            teacher_id=self.teacher_id,
            title=title if title is not None else self.title,
            starts_at=starts_at if starts_at is not None else self.starts_at,
            duration_minutes=(
                duration_minutes if duration_minutes is not None else self.duration_minutes
            ),
            access_code=self.access_code,
            course_id=None
            if clear_course
            else (course_id if course_id is not None else self.course_id),
            description=(
                None
                if clear_description
                else (description if description is not None else self.description)
            ),
            entry_tolerance_minutes=(
                entry_tolerance_minutes
                if entry_tolerance_minutes is not None
                else self.entry_tolerance_minutes
            ),
            preset=nuevo_preset,
            max_attempts=self.max_attempts,
            shuffle_questions=(
                shuffle_questions if shuffle_questions is not None else self.shuffle_questions
            ),
            question_pool_size=(
                None
                if clear_pool_size
                else (
                    question_pool_size
                    if question_pool_size is not None
                    else self.question_pool_size
                )
            ),
            shuffle_options=shuffle_options
            if shuffle_options is not None
            else self.shuffle_options,
            allow_back_navigation=(
                allow_back_navigation
                if allow_back_navigation is not None
                else self.allow_back_navigation
            ),
            reveal_code_at_start=(
                reveal_code_at_start
                if reveal_code_at_start is not None
                else self.reveal_code_at_start
            ),
            show_answers_after_submission=(
                show_answers_after_submission
                if show_answers_after_submission is not None
                else self.show_answers_after_submission
            ),
            suspicious_activity_limit=(
                None
                if clear_suspicious_activity_limit
                else (
                    suspicious_activity_limit
                    if suspicious_activity_limit is not None
                    else self.suspicious_activity_limit
                )
            ),
            max_score=max_score if max_score is not None else self.max_score,
            modules=modulos,
            session_id=self.id,
        )


def _custom_modules(
    chosen: Mapping[SupervisionModule, Mapping[str, Any] | None],
) -> dict[SupervisionModule, dict[str, Any]]:
    """Los modulos que eligio el docente, con los umbrales que no envio.

    El docente elige *que* se vigila, no los umbrales: la pantalla manda cada
    modulo vacio y aqui se completa con `DEFAULT_MODULE_SETTINGS`. Sin esto, un
    examen personalizado llegaba al servicio de IA sin umbral de similitud y al
    cliente sin los numeros que usan los presets. Lo que si se envia manda sobre
    el valor por defecto.

    Raises:
        InvalidExamSessionError: si no se activa nada, o si un modulo necesita
            otro que no esta.
    """
    if not chosen:
        raise InvalidExamSessionError(
            "Un examen con preset 'custom' tiene que activar al menos un modulo"
        )

    for module, needs in MODULE_REQUIRES.items():
        if module in chosen and needs not in chosen:
            raise InvalidExamSessionError(
                f"El modulo {module.value} necesita {needs.value}: sin la verificacion "
                "inicial no hay rostro con el que comparar"
            )

    return {
        module: {**DEFAULT_MODULE_SETTINGS.get(module, {}), **(settings or {})}
        for module, settings in sorted(chosen.items())
    }


def _validate_max_score(value: Decimal) -> None:
    if value <= 0:
        raise InvalidExamSessionError("La nota maxima debe ser mayor que cero")
    if value > HIGHEST_MAX_SCORE:
        raise InvalidExamSessionError(f"La nota maxima no puede pasar de {HIGHEST_MAX_SCORE}")


def ensure_starts_in_future(starts_at: datetime, now: datetime) -> None:
    """Un examen nuevo, o uno al que se le cambia la hora, no puede empezar en el pasado.

    Se deja un margen de `PAST_START_GRACE` para el examen que se programa «para ya».

    Raises:
        InvalidExamSessionError: si `starts_at` ya pasó.
    """
    if starts_at < now - PAST_START_GRACE:
        raise InvalidExamSessionError(
            "La fecha y hora de inicio ya pasaron: elige una fecha futura"
        )
