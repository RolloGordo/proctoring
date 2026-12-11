"""Casos de uso de preguntas: crearlas, listarlas y servirlas al estudiante."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from decimal import Decimal
from uuid import UUID

from proctoring_api.application.exam_questions import questions_for
from proctoring_api.application.ports.clock import Clock
from proctoring_api.application.ports.exam_session_repository import ExamSessionRepository
from proctoring_api.application.ports.participant_repository import ParticipantRepository
from proctoring_api.application.ports.question_bank_repository import QuestionBankRepository
from proctoring_api.application.ports.question_repository import QuestionRepository
from proctoring_api.application.session_access import ensure_teacher_owns_session

# El mismo error que al editar el examen, y a proposito: para el docente es la
# misma situacion —hay gente dentro— y merece el mismo mensaje y el mismo codigo.
from proctoring_api.application.use_cases.edit_exam_session import ExamInUseError
from proctoring_api.application.use_cases.manage_enrollment import (
    DEFAULT_DEV_STUDENT_ID,
    ExamCancelledError,
    ensure_can_take_exam,
)
from proctoring_api.domain.errors import AuthorizationError
from proctoring_api.domain.exam_session import ExamSession
from proctoring_api.domain.question import (
    ExamQuestion,
    InvalidQuestionError,
    Question,
    QuestionType,
)
from proctoring_api.domain.question_bank import shuffle_options
from proctoring_api.domain.user import AuthenticatedUser

#: Tope por sesion. No es arbitrario: cada pregunta y sus opciones viajan al
#: cliente, y un examen de miles de preguntas seria un error del docente o un
#: intento de agotar la memoria del servicio.
MAX_QUESTIONS_PER_SESSION = 200


@dataclass(frozen=True, slots=True)
class NewQuestion:
    """Una pregunta a crear, ya con los tipos correctos."""

    question_type: QuestionType
    statement: str
    points: Decimal = Decimal(1)
    options: list[tuple[str, bool]] = field(default_factory=list)
    correct_numeric_answer: Decimal | None = None
    numeric_tolerance: Decimal | None = None
    correct_text_answer: str | None = None
    source_format: str | None = None


@dataclass(frozen=True, slots=True)
class BankQuestionSelection:
    question: Question
    bank_name: str
    included: bool


class SessionBankQuestionSelection:
    """Lee y guarda qué preguntas de los bancos usa un examen."""

    def __init__(
        self,
        questions: QuestionRepository,
        sessions: ExamSessionRepository,
        banks: QuestionBankRepository,
        participants: ParticipantRepository | None = None,
    ) -> None:
        self._questions = questions
        self._sessions = sessions
        self._banks = banks
        self._participants = participants

    def list(
        self, session_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[BankQuestionSelection]:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo el docente puede revisar las preguntas del examen")
        ensure_teacher_owns_session(self._sessions, session_id, actor)
        bancos = self._banks.list_session_banks(session_id)
        preguntas = self._questions.list_by_banks([banco.id for banco in bancos])
        excluidas = self._banks.list_excluded_questions(session_id)
        puntajes = self._banks.list_question_points(session_id)
        # Las claves admiten `None` porque `Question.bank_id` es opcional: una
        # pregunta propia del examen no tiene banco.
        nombre_por_id: dict[UUID | None, str] = {banco.id: banco.name for banco in bancos}
        orden_bancos: dict[UUID | None, int] = {
            banco.id: indice for indice, banco in enumerate(bancos)
        }
        preguntas_ordenadas = sorted(
            preguntas,
            key=lambda pregunta: (
                orden_bancos.get(pregunta.bank_id, len(bancos)),
                pregunta.position,
                str(pregunta.id),
            ),
        )
        return [
            BankQuestionSelection(
                question=(
                    replace(pregunta, points=puntajes[pregunta.id])
                    if pregunta.id in puntajes
                    else pregunta
                ),
                bank_name=nombre_por_id.get(pregunta.bank_id, "Banco"),
                included=pregunta.id not in excluidas,
            )
            for pregunta in preguntas_ordenadas
        ]

    def save(
        self,
        session_id: UUID,
        excluded_question_ids: Sequence[UUID],
        *,
        question_points: Mapping[UUID, Decimal] | None = None,
        actor: AuthenticatedUser | None = None,
    ) -> Sequence[BankQuestionSelection]:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo el docente puede cambiar las preguntas del examen")
        ensure_teacher_owns_session(self._sessions, session_id, actor)
        if self._participants is not None and self._participants.list_by_session(session_id):
            raise ExamInUseError(
                "Este examen ya tiene participantes; no se puede cambiar qué preguntas contiene."
            )

        disponibles = self.list(session_id, actor=actor)
        ids_disponibles = {seleccion.question.id for seleccion in disponibles}
        excluidas = set(excluded_question_ids)
        if not ids_disponibles:
            raise InvalidQuestionError("Asocia primero un banco que tenga preguntas.")
        if not excluidas <= ids_disponibles:
            raise InvalidQuestionError(
                "La selección contiene preguntas que no pertenecen a los bancos de este examen."
            )
        if ids_disponibles <= excluidas:
            raise InvalidQuestionError("Deja al menos una pregunta incluida en el examen.")

        puntajes = dict(question_points or {})
        if not puntajes.keys() <= ids_disponibles:
            raise InvalidQuestionError(
                "Los puntajes incluyen preguntas que no pertenecen a este examen."
            )
        if any(not Decimal(0) <= puntos <= Decimal(100) for puntos in puntajes.values()):
            raise InvalidQuestionError("Cada pregunta debe valer entre 0 y 100 puntos.")

        self._banks.replace_excluded_questions(session_id, sorted(excluidas, key=str))
        self._banks.replace_question_points(session_id, puntajes)
        return self.list(session_id, actor=actor)


class AddQuestions:
    """Anade preguntas al final del examen. Solo el docente dueno.

    Y solo mientras nadie haya entregado. `UpdateQuestion` y `DeleteQuestion`
    ya se negaban a tocar una pregunta contestada, pero *anadir* no comprobaba
    nada: un examen entregado admitia preguntas nuevas, que aparecian en el
    expediente del docente como si hubieran formado parte de la prueba.

    El corte es la **entrega**, no la matricula. Un docente matricula a su clase
    y sigue preparando el examen hasta el dia antes: eso es trabajo normal. Lo
    que no puede es anadir una pregunta a una prueba que alguien ya rindio.
    """

    def __init__(
        self,
        questions: QuestionRepository,
        sessions: ExamSessionRepository | None = None,
        participants: ParticipantRepository | None = None,
    ) -> None:
        self._questions = questions
        self._sessions = sessions
        self._participants = participants

    def execute(
        self,
        session_id: UUID,
        nuevas: Sequence[NewQuestion],
        *,
        actor: AuthenticatedUser | None = None,
    ) -> Sequence[Question]:
        """Crea las preguntas y devuelve lo guardado.

        Raises:
            AuthorizationError: si quien pide no es el docente dueno.
            ExamInUseError: si algun estudiante ya entro al examen.
            InvalidQuestionError: si alguna pregunta viola una regla, o si se
                pasa del tope por sesion.
        """
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError("Solo un docente puede anadir preguntas a un examen")
        ensure_teacher_owns_session(self._sessions, session_id, actor)

        if self._participants is not None and any(
            participante.has_submitted
            for participante in self._participants.list_by_session(session_id)
        ):
            raise ExamInUseError(
                "Este examen ya lo entrego alguien: no se le pueden anadir preguntas. "
                "Duplica el examen si necesitas una version con mas preguntas."
            )

        if not nuevas:
            raise InvalidQuestionError("No se envio ninguna pregunta")

        ya_hay = self._questions.count_by_session(session_id)
        if ya_hay + len(nuevas) > MAX_QUESTIONS_PER_SESSION:
            raise InvalidQuestionError(
                f"Un examen admite como maximo {MAX_QUESTIONS_PER_SESSION} preguntas "
                f"(tiene {ya_hay})"
            )

        # Se construyen TODAS antes de guardar ninguna: si la tercera es
        # invalida, el docente no se queda con dos preguntas sueltas y un error.
        construidas = [
            Question.create(
                session_id=session_id,
                position=ya_hay + indice,
                question_type=nueva.question_type,
                statement=nueva.statement,
                points=nueva.points,
                options=nueva.options,
                correct_numeric_answer=nueva.correct_numeric_answer,
                numeric_tolerance=nueva.numeric_tolerance,
                correct_text_answer=nueva.correct_text_answer,
                source_format=nueva.source_format,
            )
            for indice, nueva in enumerate(nuevas, start=1)
        ]

        self._questions.save_many(construidas)
        return construidas


class ListSessionQuestions:
    """Preguntas **con** sus respuestas correctas. Solo para el docente dueno."""

    def __init__(
        self, questions: QuestionRepository, sessions: ExamSessionRepository | None = None
    ) -> None:
        self._questions = questions
        self._sessions = sessions

    def execute(
        self, session_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[Question]:
        if actor is not None and not actor.is_teacher:
            raise AuthorizationError(
                "Las respuestas correctas solo las ve el docente. Para rendir el "
                "examen usa el endpoint del examen."
            )
        ensure_teacher_owns_session(self._sessions, session_id, actor)

        return self._questions.list_by_session(session_id)


class GetExamQuestions:
    """Preguntas **sin** respuestas correctas, para rendir el examen.

    Tres cosas lo protegen: el tipo que devuelve no tiene dónde guardar la
    respuesta; la ventana del examen se comprueba antes, porque si no un
    estudiante podría descargarlo la noche anterior; y se exige estar
    **matriculado**, porque conocer el `session_id` de un examen ajeno no debería
    dar acceso a sus preguntas.

    Si el examen tiene bancos atados, las preguntas salen de ahí y se **sortean
    por estudiante**. El sorteo es determinista: el mismo estudiante recibe
    siempre las mismas, aunque recargue la página a mitad del examen. Si no lo
    fuera, al recargar vería preguntas nuevas y perdería lo respondido.
    """

    def __init__(
        self,
        questions: QuestionRepository,
        sessions: ExamSessionRepository,
        clock: Clock,
        participants: ParticipantRepository | None = None,
        dev_student_id: UUID = DEFAULT_DEV_STUDENT_ID,
        banks: QuestionBankRepository | None = None,
    ) -> None:
        self._questions = questions
        self._sessions = sessions
        self._clock = clock
        self._participants = participants
        self._dev_student_id = dev_student_id
        self._banks = banks

    def execute(
        self, session_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[ExamQuestion]:
        """Devuelve el examen tal como lo ve el estudiante.

        Raises:
            AuthorizationError: si un docente lo pide por aqui (tiene su propio
                endpoint), si la sesion no existe, o si el examen todavia no
                empezo o ya termino.
        """
        if actor is not None and actor.is_teacher:
            raise AuthorizationError(
                "Un docente ve su examen con las respuestas desde su panel, no por aqui"
            )

        sesion = self._sessions.find_by_id(session_id)
        if sesion is None:
            raise AuthorizationError("No tienes acceso a este examen")

        # Lo primero: un estudiante ya dentro cuando su docente cancela el examen
        # tiene que entender que paso, no leer "revisa la hora de inicio".
        if sesion.is_cancelled:
            raise ExamCancelledError(
                "Tu docente cancelo este examen mientras lo rendias. "
                "Lo que respondiste se guardo; habla con el."
            )

        ahora = self._clock.now()
        if not (sesion.starts_at <= ahora <= sesion.ends_at):
            raise AuthorizationError(
                "El examen no esta abierto en este momento. Revisa la hora de inicio."
            )

        # Conocer el session_id no basta: hay que estar matriculado, haber
        # consentido, tener la identidad resuelta y no haber entregado.
        ensure_can_take_exam(self._participants, session_id, actor, self._dev_student_id)

        preguntas = [pregunta.for_student() for pregunta in self._para(sesion, actor)]
        if not sesion.shuffle_options:
            return preguntas
        semilla = self._semilla(sesion, actor)
        return [shuffle_options(p, session_id=sesion.id, participant_id=semilla) for p in preguntas]

    def _semilla(self, sesion: ExamSession, actor: AuthenticatedUser | None) -> UUID:
        """La matrícula si existe (como el sorteo de preguntas), si no el estudiante."""
        estudiante = actor.id if actor is not None else self._dev_student_id
        if self._participants is not None:
            participante = self._participants.find(sesion.id, estudiante)
            if participante is not None:
                return participante.id
        return estudiante

    def _para(self, sesion: ExamSession, actor: AuthenticatedUser | None) -> Sequence[Question]:
        """Las preguntas que le tocan a este estudiante.

        El sorteo lo hace `questions_for`, que comparte con la calificación: si
        cada uno tuviera el suyo y se separaran, se calificaría al estudiante por
        preguntas que nunca vio.
        """
        # La semilla del sorteo es la **matrícula**, no el estudiante: así dos
        # intentos del mismo examen pueden traer preguntas distintas, que es lo
        # que se espera de un segundo intento.
        participante = (
            self._participants.find(
                sesion.id, actor.id if actor is not None else self._dev_student_id
            )
            if self._participants is not None
            else None
        )
        if participante is None:
            # Sin matrícula no se llega aquí (lo impide `ensure_can_take_exam`),
            # salvo en el modo sin autenticación sin repositorio de matrículas.
            estudiante_id = actor.id if actor is not None else self._dev_student_id
            return questions_for(sesion, estudiante_id, self._questions, self._banks)

        return questions_for(sesion, participante.id, self._questions, self._banks)


class GetSubmittedExamQuestions:
    """Las preguntas que le tocaron, para repasar un examen **ya entregado**.

    Es a proposito una lectura distinta de `GetExamQuestions`, y no un parametro
    suyo. Aquella protege el examen **mientras se rinde**: exige la ventana
    abierta y que no se haya entregado, porque si no un estudiante se descargaria
    el examen la noche anterior. Reutilizarla para repasar hacia que un examen
    terminado no se pudiera volver a ver nunca -- justo cuando el estudiante
    quiere verlo, y justo lo que el sistema le promete al decirle que puede
    consultar su evidencia.

    Aqui lo que protege es otra cosa: solo se abre **despues de entregar**, y
    solo para quien entrego. Antes de entregar no hay nada que repasar, y dejarla
    abierta seria otra forma de leer el examen fuera de su horario.

    El sorteo es el mismo (`questions_for` con la matricula como semilla), asi
    que las preguntas coinciden una a una con las respuestas guardadas. Si cada
    lectura sorteara por su cuenta, el repaso mostraria respuestas pegadas a
    preguntas que el estudiante nunca vio.
    """

    def __init__(
        self,
        questions: QuestionRepository,
        sessions: ExamSessionRepository,
        participants: ParticipantRepository | None = None,
        dev_student_id: UUID = DEFAULT_DEV_STUDENT_ID,
        banks: QuestionBankRepository | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._questions = questions
        self._sessions = sessions
        self._participants = participants
        self._dev_student_id = dev_student_id
        self._banks = banks
        self._clock = clock

    def execute(
        self, session_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[ExamQuestion]:
        """Devuelve el examen entregado, sin respuestas correctas.

        Raises:
            AuthorizationError: si lo pide un docente, si la sesion no existe,
                si no esta matriculado, o si todavia no ha entregado.
        """
        _, preguntas = self._entregadas(session_id, actor)
        return [pregunta.for_student() for pregunta in preguntas]

    def review(
        self, session_id: UUID, *, actor: AuthenticatedUser | None = None
    ) -> Sequence[Question]:
        """Devuelve el examen entregado **con** la clave (avance de Rider).

        Tres condiciones, y las tres hacen falta:

        - el docente lo habilito para este examen (apagado por defecto);
        - quien pregunta ya entrego;
        - **el examen ya termino para todos.** Sin esto, quien entrega a los
          cinco minutos recibe la clave mientras sus companeros siguen
          rindiendo, y se la puede pasar. Por lo mismo `execute` no la trae.

        Raises:
            AuthorizationError: si falta cualquiera de las tres, o lo que ya
                rechaza `execute`.
        """
        sesion, preguntas = self._entregadas(session_id, actor)
        if not sesion.show_answers_after_submission:
            raise AuthorizationError("El docente no habilito la revision de respuestas correctas")
        if self._clock is None or self._clock.now() < sesion.ends_at:
            raise AuthorizationError(
                "Las respuestas correctas se podran ver cuando el examen termine para todos."
            )
        return preguntas

    def _entregadas(
        self, session_id: UUID, actor: AuthenticatedUser | None
    ) -> tuple[ExamSession, Sequence[Question]]:
        """La sesion y sus preguntas completas, solo para quien ya entrego."""
        if actor is not None and actor.is_teacher:
            raise AuthorizationError(
                "Un docente revisa el examen de un estudiante desde su panel, no por aqui"
            )

        sesion = self._sessions.find_by_id(session_id)
        if sesion is None:
            raise AuthorizationError("No tienes acceso a este examen")

        quien = actor.id if actor is not None else self._dev_student_id
        participante = (
            self._participants.find(session_id, quien) if self._participants is not None else None
        )
        if self._participants is not None:
            if participante is None:
                raise AuthorizationError("No estas matriculado en este examen")
            if participante.submitted_at is None:
                raise AuthorizationError("Vas a poder repasar este examen cuando lo entregues.")

        if participante is None:
            bancos = self._banks.list_session_banks(sesion.id) if self._banks is not None else []
            preguntas = (
                self._questions.list_by_banks([b.id for b in bancos])
                if bancos
                else self._questions.list_by_session(sesion.id)
            )
        else:
            preguntas = questions_for(sesion, participante.id, self._questions, self._banks)

        return sesion, preguntas
