/**
 * Cliente de la API de proctoring.
 *
 * Los tipos reflejan `packages/contracts/event.schema.json` y los schemas de
 * `services/api`. Si la API cambia, esto tiene que cambiar en el mismo pull
 * request.
 */

import { ESPERA_SONDEO_MS } from './conexion'
import { baseApi } from './baseApi'

const BASE = baseApi()

export type EventType =
  | 'focus_lost'
  | 'copy_attempt'
  | 'gaze_away'
  | 'face_absent'
  | 'extra_person'
  | 'extra_display'
  | 'suspicious_process'
  | 'screen_share'
  | 'speech_detected'
  | 'prohibited_object'
  | 'framing_lost'
  /** La registra la API: dejaron de llegar los latidos de la app (AT-19/AT-20). */
  | 'supervision_lost'
  | 'identity_check'

export type Severity = 'low' | 'medium' | 'high'
export type SessionStatus = 'draft' | 'scheduled' | 'in_progress' | 'finished' | 'cancelled'
export type SupervisionPreset = 'basic' | 'standard' | 'strict' | 'custom'

/** Los módulos de supervisión. Igual que `supervision_module` de PostgreSQL. */
export type SupervisionModule =
  | 'face_verification'
  | 'face_reverification'
  | 'focus_loss'
  | 'copy_paste_block'
  | 'multi_monitor'
  | 'gaze'
  | 'extra_person'
  | 'objects'
  | 'external_voices'
  | 'ai_voice'
  | 'live_monitoring'
  | 'screen_capture'

/** Lo que el docente elige en un examen personalizado. Los umbrales los pone la API. */
export type ChosenModules = Partial<Record<SupervisionModule, Record<string, unknown>>>

export interface ExamSessionSummary {
  id: string
  title: string
  starts_at: string
  duration_minutes: number
  /**
   * `null` mientras el examen guarde su código (`reveal_code_at_start`).
   *
   * No es que la pantalla lo esconda: la API no lo manda. Un código que se
   * puede leer con dos días de antelación circula con dos días de antelación.
   */
  access_code: string | null
  preset: SupervisionPreset
  status: SessionStatus
}

export interface ExamSession extends ExamSessionSummary {
  teacher_id: string
  course_id: string | null
  description: string | null
  ends_at: string
  entry_tolerance_minutes: number
  max_attempts: number
  shuffle_questions: boolean
  shuffle_options: boolean
  allow_back_navigation: boolean
  /** Guarda el código de acceso hasta la hora de inicio. */
  reveal_code_at_start: boolean
  /** Permite ver la clave una vez que el estudiante haya entregado. */
  show_answers_after_submission: boolean
  question_pool_size: number | null
  /** Tope de actividades sospechosas por estudiante; `null` sin tope. */
  suspicious_activity_limit?: number | null
  /** Sobre cuánto se califica. 20 por defecto: la escala peruana. */
  max_score: string
  /** Cuándo lo canceló el docente. `null` mientras siga en pie. */
  cancelled_at: string | null
  modules: Record<string, Record<string, unknown>>
  /**
   * Todo lo que se registra: `modules` más lo que la app de escritorio vigila
   * por su cuenta en los presets. Opcional porque una API anterior a este campo
   * no lo manda (la API y la web se construyen por separado).
   */
  watched_modules?: SupervisionModule[]
}

export interface ProctoringEvent {
  id: string
  session_id: string
  student_id: string
  question_id: string | null
  event_type: EventType
  started_at: string
  duration_ms: number
  metadata: Record<string, unknown>
  evidence_path: string | null
  severity: Severity
}

/** Una señal a reportar. `student_id` tiene que ser el del token. */
export interface NewEvent {
  session_id: string
  student_id: string
  question_id?: string | null
  event_type: EventType
  /** ISO-8601 en UTC. */
  started_at: string
  duration_ms?: number
  metadata?: Record<string, unknown>
  evidence_path?: string | null
}

export interface Alert {
  id: string
  event_id: string
  session_id: string
  student_id: string
  severity: Severity
  reason: string
  created_at: string
}

/** Lo que el estudiante recibe al teclear su codigo de acceso. */
export interface JoinedExam {
  session_id: string
  title: string
  description: string | null
  starts_at: string
  ends_at: string
  duration_minutes: number
  entry_tolerance_minutes: number
  can_enter_now: boolean
  modules: Record<string, Record<string, unknown>>
  /** Lo que se le enumera al estudiante antes de aceptar. Ver `ExamSession`. */
  watched_modules?: SupervisionModule[]
  /** El código que tecleó: la API lo pide para matricularse. No lo devuelve la API. */
  access_code?: string
}

export type QuestionType =
  'multiple_choice' | 'multiple_select' | 'true_false' | 'numeric' | 'fill_blank' | 'essay'

export type VerificationStatus =
  'pending' | 'verified' | 'failed' | 'manually_approved' | 'rejected'

/** Contrato de la API para autorizar la subida directa a Storage. */
export interface IdentityPhotoUpload {
  path: string
  url: string
  token: string | null
  expires_in_seconds: number
}

export type IdentityPhotoKind = 'reference_face' | 'image'

/** Opcion como la ve el estudiante: sin `is_correct`. */
export interface ExamOption {
  id: string
  position: number
  option_text: string
}

/** Pregunta como la ve el estudiante: sin respuestas correctas. */
export interface ExamQuestion {
  id: string
  position: number
  question_type: QuestionType
  statement: string
  points: string
  options: ExamOption[]
}

/** Opcion con la marca de correcta. Solo llega al docente. */
export interface QuestionOption extends ExamOption {
  is_correct: boolean
}

/** Pregunta con su respuesta correcta. Solo llega al docente. */
export interface Question extends Omit<ExamQuestion, 'options'> {
  session_id: string | null
  bank_id?: string | null
  options: QuestionOption[]
  correct_numeric_answer: string | null
  numeric_tolerance: string | null
  correct_text_answer: string | null
}

export interface StudentAnswer {
  selected_option_id: string | null
  selected_option_ids: string[]
  text_answer: string | null
  numeric_answer: string | null
  is_correct: boolean | null
  /** `null` en un desarrollo que todavía no se califica. */
  points_awarded: string | null
  answered_at: string
}

export interface SubmissionAnswers {
  student_id: string
  submitted_at: string | null
  score: number | null
  max_score: string
  pending_manual: boolean
  items: Array<{ question: Question; answer: StudentAnswer | null }>
}

export interface NewQuestion {
  question_type: QuestionType
  statement: string
  points?: string
  options?: Array<{ option_text: string; is_correct: boolean }>
  correct_numeric_answer?: string | null
  correct_text_answer?: string | null
}

export interface Participant {
  id: string
  session_id: string
  student_id: string
  attempt: number
  verification_status: VerificationStatus
  consent_at: string | null
  verified_at: string | null
  started_at: string | null
  submitted_at: string | null
  can_take_exam: boolean
  /** Puntos ganados en lo que se corrige solo. `null` si aún no hay nota. */
  score: number | null
  /** Quién es. Solo lo trae la sala de espera del docente. */
  student_name?: string | null
  student_email?: string | null
  /** Último latido de la app de escritorio (AT-19/AT-20). */
  last_heartbeat_at?: string | null
  heartbeat_client?: 'desktop' | 'desktop_unverified' | null
  /** Desde cuándo se cortó la supervisión, si se cortó y no volvió. */
  supervision_lost_at?: string | null
}

/** Una respuesta guardada. No lleva si acertó: eso no lo sabe el estudiante. */
export interface Answer {
  question_id: string
  selected_option_id: string | null
  selected_option_ids: string[]
  text_answer: string | null
  numeric_answer: string | null
  answered_at: string
}

/** Una respuesta a guardar. Qué campo se usa depende del tipo de pregunta. */
export interface NewAnswer {
  question_id: string
  selected_option_id?: string | null
  /** Para las preguntas de varias respuestas correctas. */
  selected_option_ids?: string[] | null
  text_answer?: string | null
  numeric_answer?: string | null
}

/** Un examen del panel del estudiante: a cual entró y en qué punto está. */
export interface MyExam {
  session_id: string
  title: string
  description: string | null
  starts_at: string
  ends_at: string
  duration_minutes: number
  entry_tolerance_minutes: number
  can_enter_now: boolean
  modules: Record<string, Record<string, unknown>>
  watched_modules?: SupervisionModule[]
  /** Si se puede volver a una pregunta ya respondida. */
  allow_back_navigation: boolean
  verification_status: VerificationStatus
  can_take_exam: boolean
  consent_at: string | null
  submitted_at: string | null
  /** Puntos ganados en lo que se corrige solo. `null` si aún no hay nota. */
  score: number | null
  /** Si el docente retiró el examen. */
  cancelled: boolean
  /** Sobre cuánto se califica, para mostrar «13.5 de 20». */
  max_score: number | null
  /** Hay desarrollos que el docente todavía no califica: la nota es parcial. */
  pending_manual_review: boolean
}

export type DecisionType = 'confirmed' | 'dismissed' | 'retake'
export type RiskLevel = 'low' | 'medium' | 'high'

/** Lo que un tipo de señal aporta al riesgo. */
export interface SignalRisk {
  event_type: EventType
  count: number
  total_duration_ms: number
  points: number
  max_severity: Severity
}

/** Cuánta atención merece un caso y por qué. Un auditor: no es un veredicto. */
export interface Risk {
  score: number
  level: RiskLevel
  signals: SignalRisk[]
}

/** Respuesta de `POST /events`. `warnings` solo si el examen tiene tope. */
export interface EventCreated {
  id: string
  severity: Severity
  warnings?: number | null
  warning_limit?: number | null
}

/** Cuántas advertencias lleva el estudiante y el tope del examen. */
export interface Advertencias {
  advertencias: number
  tope: number
}

export const EVENTO_ADVERTENCIAS = 'proctoring:advertencias'

/** El riesgo de un estudiante dentro de una sesión (`GET /sessions/{id}/risk`). */
export interface StudentRisk {
  student_id: string
  score: number
  level: RiskLevel
  signal_count: number
  top_signal: EventType | null
  /** Advertencias y tope del examen. Sin tope, `warning_limit` es `null`. */
  warnings: number
  warning_limit: number | null
  /** Llegó al tope que fijó el docente. */
  over_limit: boolean
}

/** Una decisión del docente. Es evidencia: no se edita, se agrega otra. */
export interface Decision {
  id: string
  session_id: string
  student_id: string
  teacher_id: string
  decision: DecisionType
  justification: string
  decided_at: string
}

/** Lo que el servicio de IA midió sobre un fragmento de audio. */
export interface AudioAnalysis {
  /**
   * El evento del que salió.
   *
   * La **ruta del fragmento** no está aquí, está en ese evento
   * (`ProctoringEvent.evidence_path`): el audio es evidencia del evento, y el
   * análisis es lo que se midió sobre él.
   */
  event_id: string
  transcript: string | null
  /** Parecido con el enunciado de la pregunta, de 0 a 1. */
  similarity: number | null
  /** Qué tan sintética suena la segunda voz, de 0 a 1. */
  synthetic_voice_score: number | null
  /** La pregunta con la que se pareció, si hubo alguna. */
  matched_question_id: string | null
  processing_ms: number | null
  processed_at: string
  /**
   * Si este fragmento generó alerta.
   *
   * `alerted` indica si el análisis de IA encontró evidencia adicional de
   * consulta a un asistente. La señal base por habla ya genera una alerta
   * cuando el examen prohíbe hablar.
   */
  alerted: boolean
}

/** Todo lo que el docente necesita para decidir sobre un estudiante. */
export interface CaseFile {
  participant: Participant
  events: ProctoringEvent[]
  alerts: Alert[]
  /** De la más reciente a la más antigua: la primera es la vigente. */
  decisions: Decision[]
  risk: Risk
  audio_analyses: AudioAnalysis[]
}

/** Qué bucket mirar. El mismo valor que pide la API. */
export type EvidenceKind = 'image' | 'audio' | 'reference_face'

/** Un curso del docente. */
export interface Course {
  id: string
  name: string
  section: string | null
  created_at: string
  student_count: number
  /** URL firmada de la portada, válida una hora; `null` si el curso no tiene imagen. */
  cover_url: string | null
}

/** Formatos de portada que acepta la API (y el bucket `course-covers`). */
export type CoverContentType = 'image/webp' | 'image/jpeg' | 'image/png'

/** Un estudiante matriculado en un curso. */
export interface CourseMember {
  student_id: string
  /** `null` si la persona ya no tiene perfil: sigue matriculada, y se muestra. */
  email: string | null
  full_name: string | null
  enrolled_at: string
}

/** Un examen de una clase: cuándo es, sin el código para rendirlo. */
export interface MyCourseExam {
  session_id: string
  title: string
  starts_at: string
  ends_at: string
  duration_minutes: number
}

/** Una clase del estudiante, con los exámenes que le tocan. */
export interface MyCourse {
  id: string
  name: string
  section: string | null
  exams: MyCourseExam[]
  /** URL firmada de la portada que puso el docente, válida una hora; `null` si no tiene. */
  cover_url: string | null
}

export interface NewExamSession {
  title: string
  starts_at: string
  duration_minutes: number
  description?: string | null
  /** Curso al que pertenece. Tiene que ser del propio docente. */
  course_id?: string | null
  entry_tolerance_minutes?: number
  preset?: SupervisionPreset
  /**
   * Cuántas preguntas recibe cada estudiante de las que hay en los bancos
   * atados. `null` es "todas". Sin bancos no tiene efecto.
   */
  question_pool_size?: number | null
  /** Sobre cuánto se califica. 20 por defecto: es la escala peruana. */
  max_score?: string | number | null
  /** Guarda el código de acceso hasta la hora de inicio. */
  reveal_code_at_start?: boolean
  show_answers_after_submission?: boolean
  /** Solo con `preset: 'custom'`: los módulos que eligió el docente. */
  modules?: ChosenModules
}

/**
 * Lo que se quiere cambiar de un examen. Lo que no se envía no se toca.
 *
 * Para **vaciar** un campo opcional están los `clear_*`: `null` ya significa
 * "no lo cambies", así que con un solo mecanismo no habría forma de quitarle la
 * descripción a un examen que ya la tiene.
 */
export interface ExamSessionChanges {
  title?: string
  starts_at?: string
  duration_minutes?: number
  entry_tolerance_minutes?: number
  description?: string
  course_id?: string
  preset?: SupervisionPreset
  max_score?: string | number
  question_pool_size?: number
  /** Tope de actividades sospechosas por estudiante (1 a 100). */
  suspicious_activity_limit?: number
  shuffle_questions?: boolean
  shuffle_options?: boolean
  allow_back_navigation?: boolean
  reveal_code_at_start?: boolean
  show_answers_after_submission?: boolean
  /** Solo con `preset: 'custom'`. */
  modules?: ChosenModules
  clear_description?: boolean
  clear_course?: boolean
  clear_pool_size?: boolean
  clear_suspicious_activity_limit?: boolean
}

/** Lo que se quiere cambiar de una pregunta. Las opciones van enteras o no van. */
export interface QuestionChanges {
  statement?: string
  points?: string
  options?: Array<{ option_text: string; is_correct: boolean }>
  correct_numeric_answer?: string
  numeric_tolerance?: string
  correct_text_answer?: string
}

/** Un banco de preguntas reutilizable, con cuántas tiene. */
export interface QuestionBank {
  id: string
  name: string
  course_id: string | null
  description: string | null
  created_at: string
  question_count: number
  attached_to_exam?: boolean
}

/** Un ítem que no entró, o que se califica distinto aquí que en el origen. */
export interface QtiIssue {
  item_id: string
  reason: string
}

export interface QtiImportResult {
  imported_count: number
  imported: Question[]
  /** Ítems que no se pudieron representar sin cambiarles cómo se califican. */
  skipped: QtiIssue[]
  /** Preguntas que **sí** entraron, pero con una diferencia que conviene mirar. */
  warnings: QtiIssue[]
  dry_run: boolean
}

export interface NewQuestionBank {
  name: string
  course_id?: string | null
  description?: string | null
}

export interface QuestionBankChanges {
  name?: string
  description?: string
  course_id?: string
  clear_course?: boolean
  clear_description?: boolean
}

export interface SessionBankQuestion {
  question: Question
  bank_name: string
  included: boolean
}

export interface BankQuestionPoint {
  question_id: string
  points: string
}

/** Error de la API con su código, para poder distinguir 401 de 403 de 400. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

/** Lo que se espera antes de reintentar una lectura que no conectó. */
const ESPERA_REINTENTO_MS = 2_000

/** El aviso de que no se pudo conectar, con la ayuda que corresponda al sitio. */
function mensajeSinConexion(): string {
  const enLocal = /^https?:\/\/(localhost|127\.0\.0\.1)/.test(BASE)
  return enLocal
    ? `No se pudo conectar con la API en ${BASE}. Iníciala con "docker compose up -d api".`
    : `No se pudo conectar con la API en ${BASE}. Puede estar despertando: espera unos ` +
        'segundos y vuelve a intentarlo. Si sigue igual, avisa a quien la administra.'
}

/**
 * Lecturas iguales en curso, compartidas.
 *
 * El editor del examen, sus pestañas y los avisos piden lo mismo a la vez al
 * abrirse (los participantes salían tres veces y los bancos dos): con esto sale
 * una sola petición por URL y token mientras la primera no termina. Cada quien
 * recibe su propia copia, para que nadie modifique el resultado de otro. No
 * guarda nada después: la siguiente lectura vuelve a preguntar.
 */
const lecturasEnCurso = new Map<string, Promise<unknown>>()

async function request<T>(path: string, init?: RequestInit, token?: string): Promise<T> {
  const esLectura = !init?.method || init.method.toUpperCase() === 'GET'
  if (!esLectura || init?.body !== undefined) return pedir<T>(path, init, token)
  const clave = `${path}|${token ?? ''}`
  let enCurso = lecturasEnCurso.get(clave) as Promise<T> | undefined
  if (!enCurso) {
    enCurso = pedir<T>(path, init, token).finally(() => lecturasEnCurso.delete(clave))
    lecturasEnCurso.set(clave, enCurso)
  }
  const resultado = await enCurso
  return resultado === undefined ? resultado : structuredClone(resultado)
}

async function pedir<T>(path: string, init?: RequestInit, token?: string): Promise<T> {
  const headers = new Headers(init?.headers)
  // JSON salvo que quien llama diga otra cosa: la importación QTI manda el
  // archivo tal cual, y con `set` incondicional se anunciaba como JSON.
  if (!headers.has('Content-Type')) headers.set('Content-Type', 'application/json')
  // La API acepta peticiones sin token solo con AUTH_ENABLED=false, que es el
  // modo de desarrollo local. En cuanto se active, sin token responde 401.
  if (token) headers.set('Authorization', `Bearer ${token}`)

  let response: Response
  try {
    response = await fetch(`${BASE}${path}`, { ...init, headers })
  } catch (fallo) {
    if (!(fallo instanceof TypeError)) throw fallo

    // Un `TypeError` aquí es un fallo de conexión, no una respuesta de error.
    //
    // En producción la causa habitual es que la API estaba dormida: el plan
    // gratuito la apaga sin uso y tarda cerca de un minuto en volver. La
    // primera pantalla que se abra tras un rato se come ese fallo. Reintentar
    // una vez convierte un error alarmante en una carga lenta.
    //
    // Solo las lecturas. Reintentar un envío puede guardarlo dos veces, y
    // aquí se crean exámenes y se entregan respuestas.
    const esLectura = !init?.method || init.method.toUpperCase() === 'GET'
    if (esLectura) {
      await new Promise((seguir) => setTimeout(seguir, ESPERA_REINTENTO_MS))
      try {
        response = await fetch(`${BASE}${path}`, { ...init, headers })
      } catch {
        throw new Error(mensajeSinConexion())
      }
    } else {
      throw new Error(mensajeSinConexion())
    }
  }

  if (!response.ok) {
    throw new ApiError(response.status, await describeError(response))
  }

  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

/** Saca el mensaje del cuerpo, que la API devuelve en `detail`. */
async function describeError(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string') return body.detail
    // 422 de Pydantic: `detail` es una lista de errores por campo.
    if (Array.isArray(body.detail)) {
      return body.detail
        .map((item) => {
          const e = item as { loc?: unknown[]; msg?: string }
          const campo = Array.isArray(e.loc) ? e.loc.slice(1).join('.') : ''
          return campo ? `${campo}: ${e.msg}` : (e.msg ?? '')
        })
        .filter(Boolean)
        .join(' · ')
    }
  } catch {
    // Cuerpo vacío o no JSON: se usa el texto del estado.
  }
  return `${response.status} ${response.statusText}`
}

export interface NewAccount {
  email: string
  password: string
  full_name: string
  role: 'teacher' | 'student'
  student_code?: string | null
}

export interface RegisteredAccount {
  id: string
  email: string
  full_name: string
  role: 'teacher' | 'student'
}

export const api = {
  /** Registro público: sin token, porque quien se registra aún no tiene cuenta. */
  registerAccount: (data: NewAccount): Promise<RegisteredAccount> =>
    request('/api/v1/accounts', { method: 'POST', body: JSON.stringify(data) }),

  health: (): Promise<{ status: string; env: string; version: string; auth: string }> =>
    request('/health'),
  probe: async (): Promise<boolean> => {
    try {
      const response = await fetch(`${BASE}/health`, {
        cache: 'no-store',
        signal: AbortSignal.timeout(ESPERA_SONDEO_MS)
      })
      return response.ok
    } catch {
      return false
    }
  },

  listSessions: (token?: string): Promise<ExamSessionSummary[]> =>
    request('/api/v1/sessions', undefined, token),

  getSession: (id: string, token?: string): Promise<ExamSession> =>
    request(`/api/v1/sessions/${id}`, undefined, token),

  createSession: (data: NewExamSession, token?: string): Promise<ExamSession> =>
    request('/api/v1/sessions', { method: 'POST', body: JSON.stringify(data) }, token),

  updateSession: (id: string, changes: ExamSessionChanges, token?: string): Promise<ExamSession> =>
    request(`/api/v1/sessions/${id}`, { method: 'PATCH', body: JSON.stringify(changes) }, token),

  cancelSession: (id: string, token?: string): Promise<ExamSession> =>
    request(`/api/v1/sessions/${id}/cancel`, { method: 'POST' }, token),

  deleteSession: (id: string, token?: string): Promise<void> =>
    request(`/api/v1/sessions/${id}`, { method: 'DELETE' }, token),

  updateQuestion: (id: string, changes: QuestionChanges, token?: string): Promise<Question> =>
    request(`/api/v1/questions/${id}`, { method: 'PATCH', body: JSON.stringify(changes) }, token),

  deleteQuestion: (id: string, token?: string): Promise<void> =>
    request(`/api/v1/questions/${id}`, { method: 'DELETE' }, token),

  joinExam: (accessCode: string, token?: string): Promise<JoinedExam> =>
    request(
      '/api/v1/sessions/join',
      { method: 'POST', body: JSON.stringify({ access_code: accessCode }) },
      token
    ),

  /** Lo que respondió el estudiante, pregunta por pregunta (AD-01). */
  submissionAnswers: (sessionId: string, studentId: string, token?: string): Promise<SubmissionAnswers> =>
    request(`/api/v1/sessions/${sessionId}/students/${studentId}/answers`, undefined, token),

  /** Pone los puntos de un desarrollo y devuelve la nota recalculada. */
  gradeEssay: (
    sessionId: string,
    studentId: string,
    questionId: string,
    points: string,
    token?: string
  ): Promise<SubmissionAnswers> =>
    request(
      `/api/v1/sessions/${sessionId}/students/${studentId}/answers/${questionId}/grade`,
      { method: 'PUT', body: JSON.stringify({ points }) },
      token
    ),

  reviewCase: (sessionId: string, studentId: string, token?: string): Promise<CaseFile> =>
    request(`/api/v1/sessions/${sessionId}/students/${studentId}/case`, undefined, token),

  /**
   * URL temporal para ver una captura o escuchar un fragmento.
   *
   * Los tres buckets son privados: sin esto, un `evidence_path` no se puede
   * abrir desde el navegador. **El enlace caduca** (`expires_in_seconds`), así
   * que se pide cuando el docente va a mirar, no al cargar la pantalla.
   */
  evidenceUrl: (
    sessionId: string,
    studentId: string,
    path: string,
    kind: EvidenceKind,
    token?: string
  ): Promise<{ url: string; expires_in_seconds: number }> =>
    request(
      `/api/v1/sessions/${sessionId}/students/${studentId}/evidence-url`,
      { method: 'POST', body: JSON.stringify({ path, kind }) },
      token
    ),

  decide: (
    sessionId: string,
    studentId: string,
    decision: DecisionType,
    justification: string,
    token?: string
  ): Promise<Decision> =>
    request(
      `/api/v1/sessions/${sessionId}/students/${studentId}/decision`,
      { method: 'POST', body: JSON.stringify({ decision, justification }) },
      token
    ),

  /** El riesgo de cada estudiante, de más a menos sospechoso: el semáforo de Entregas. */
  listSessionRisk: (sessionId: string, token?: string): Promise<StudentRisk[]> =>
    request(`/api/v1/sessions/${sessionId}/risk`, undefined, token),

  listDecisions: (sessionId: string, token?: string): Promise<Decision[]> =>
    request(`/api/v1/sessions/${sessionId}/decisions`, undefined, token),

  myExams: (token?: string): Promise<MyExam[]> => request('/api/v1/me/exams', undefined, token),

  /** Lo que el docente decidió sobre mi caso, y por qué. `null` mientras no
   *  haya decisión: saber que un caso está bajo revisión no ayuda, presiona. */
  myDecision: (sessionId: string, token?: string): Promise<Decision | null> =>
    request(`/api/v1/me/exams/${sessionId}/decision`, undefined, token),

  myCourses: (token?: string): Promise<MyCourse[]> =>
    request('/api/v1/me/courses', undefined, token),

  listCourses: (token?: string): Promise<Course[]> => request('/api/v1/courses', undefined, token),

  // --- Bancos de preguntas ---

  listBanks: (token?: string): Promise<QuestionBank[]> =>
    request('/api/v1/question-banks', undefined, token),

  createBank: (data: NewQuestionBank, token?: string): Promise<QuestionBank> =>
    request('/api/v1/question-banks', { method: 'POST', body: JSON.stringify(data) }, token),

  updateBank: (id: string, changes: QuestionBankChanges, token?: string): Promise<QuestionBank> =>
    request(
      `/api/v1/question-banks/${id}`,
      { method: 'PATCH', body: JSON.stringify(changes) },
      token
    ),

  deleteBank: (bankId: string, token?: string): Promise<void> =>
    request(`/api/v1/question-banks/${bankId}`, { method: 'DELETE' }, token),

  listBankQuestions: (bankId: string, token?: string): Promise<Question[]> =>
    request(`/api/v1/question-banks/${bankId}/questions`, undefined, token),

  addBankQuestions: (
    bankId: string,
    questions: NewQuestion[],
    token?: string
  ): Promise<Question[]> =>
    request(
      `/api/v1/question-banks/${bankId}/questions`,
      { method: 'POST', body: JSON.stringify({ questions }) },
      token
    ),

  /**
   * Sube un archivo QTI a un banco. El cuerpo **es** el archivo, no un
   * formulario: es un único documento y así no hace falta multipart.
   *
   * Con `dryRun` no se guarda nada y se devuelve lo que entraría.
   */
  importQti: (
    bankId: string,
    xml: string,
    { token, dryRun = false }: { token?: string; dryRun?: boolean } = {}
  ): Promise<QtiImportResult> =>
    request(
      `/api/v1/question-banks/${bankId}/import/qti${dryRun ? '?dry_run=true' : ''}`,
      { method: 'POST', body: xml, headers: { 'Content-Type': 'application/xml' } },
      token
    ),

  listSessionBanks: (sessionId: string, token?: string): Promise<QuestionBank[]> =>
    request(`/api/v1/sessions/${sessionId}/banks`, undefined, token),

  attachBank: (
    sessionId: string,
    bankId: string,
    token?: string
  ): Promise<{ bank_id: string; already_attached: boolean }> =>
    request(
      `/api/v1/sessions/${sessionId}/banks`,
      { method: 'POST', body: JSON.stringify({ bank_id: bankId }) },
      token
    ),

  detachBank: (sessionId: string, bankId: string, token?: string): Promise<void> =>
    request(`/api/v1/sessions/${sessionId}/banks/${bankId}`, { method: 'DELETE' }, token),

  listSessionBankQuestions: (sessionId: string, token?: string): Promise<SessionBankQuestion[]> =>
    request(`/api/v1/sessions/${sessionId}/bank-questions`, undefined, token),

  saveSessionBankQuestionSelection: (
    sessionId: string,
    excludedQuestionIds: string[],
    questionPoints: BankQuestionPoint[],
    token?: string
  ): Promise<SessionBankQuestion[]> =>
    request(
      `/api/v1/sessions/${sessionId}/bank-question-selection`,
      {
        method: 'PUT',
        body: JSON.stringify({
          excluded_question_ids: excludedQuestionIds,
          question_points: questionPoints
        })
      },
      token
    ),

  getCourse: (id: string, token?: string): Promise<Course> =>
    request(`/api/v1/courses/${id}`, undefined, token),

  createCourse: (name: string, section: string | null, token?: string): Promise<Course> =>
    request('/api/v1/courses', { method: 'POST', body: JSON.stringify({ name, section }) }, token),

  deleteCourse: (id: string, token?: string): Promise<void> =>
    request(`/api/v1/courses/${id}`, { method: 'DELETE' }, token),

  /** Permiso para subir la portada directo a Storage, sin pasar por la API. */
  courseCoverUpload: (
    id: string,
    contentType: CoverContentType,
    token?: string
  ): Promise<IdentityPhotoUpload> =>
    request(
      `/api/v1/courses/${id}/cover/upload-url`,
      { method: 'POST', body: JSON.stringify({ content_type: contentType }) },
      token
    ),

  /** Fija como portada la imagen ya subida. La anterior se borra del bucket. */
  setCourseCover: (id: string, path: string, token?: string): Promise<Course> =>
    request(
      `/api/v1/courses/${id}/cover`,
      { method: 'PUT', body: JSON.stringify({ path }) },
      token
    ),

  removeCourseCover: (id: string, token?: string): Promise<Course> =>
    request(`/api/v1/courses/${id}/cover`, { method: 'DELETE' }, token),

  listCourseMembers: (id: string, token?: string): Promise<CourseMember[]> =>
    request(`/api/v1/courses/${id}/students`, undefined, token),

  unenrollStudent: (id: string, studentId: string, token?: string): Promise<void> =>
    request(`/api/v1/courses/${id}/students/${studentId}`, { method: 'DELETE' }, token),

  enrollStudent: (
    id: string,
    email: string,
    token?: string
  ): Promise<{ student: CourseMember; already_enrolled: boolean }> =>
    request(
      `/api/v1/courses/${id}/students`,
      { method: 'POST', body: JSON.stringify({ email }) },
      token
    ),

  listQuestions: (sessionId: string, token?: string): Promise<Question[]> =>
    request(`/api/v1/sessions/${sessionId}/questions`, undefined, token),

  addQuestions: (
    sessionId: string,
    questions: NewQuestion[],
    token?: string
  ): Promise<Question[]> =>
    request(
      `/api/v1/sessions/${sessionId}/questions`,
      { method: 'POST', body: JSON.stringify({ questions }) },
      token
    ),

  examQuestions: (sessionId: string, token?: string): Promise<ExamQuestion[]> =>
    request(`/api/v1/exam/${sessionId}/questions`, undefined, token),

  /** Las preguntas de un examen **ya entregado**, para repasarlo.
   *
   *  No es `examQuestions`: ese se cierra cuando pasa la hora del examen, que
   *  es lo correcto mientras se rinde pero dejaba un examen terminado imposible
   *  de consultar. Sigue sin traer las respuestas correctas. */
  submittedExamQuestions: (sessionId: string, token?: string): Promise<ExamQuestion[]> =>
    request(`/api/v1/exam/${sessionId}/submitted-questions`, undefined, token),
  submittedExamReview: (sessionId: string, token?: string): Promise<Question[]> =>
    request(`/api/v1/exam/${sessionId}/submitted-review`, undefined, token),

  /**
   * La primera vez la API exige el código de acceso (AT-09); quien ya está
   * matriculado vuelve sin él.
   */
  enroll: (
    sessionId: string,
    acceptsSupervision: boolean,
    token?: string,
    accessCode?: string
  ): Promise<Participant> =>
    request(
      `/api/v1/exam/${sessionId}/enroll`,
      {
        method: 'POST',
        body: JSON.stringify({
          accepts_supervision: acceptsSupervision,
          ...(accessCode ? { access_code: accessCode } : {})
        })
      },
      token
    ),

  myEnrollment: (sessionId: string, token?: string): Promise<Participant> =>
    request(`/api/v1/exam/${sessionId}/me`, undefined, token),

  /** HU-006: permisos para un JPEG; el binario no pasa por la API. */
  identityPhotoUpload: (
    sessionId: string,
    studentId: string,
    kind: IdentityPhotoKind,
    token?: string
  ): Promise<IdentityPhotoUpload> =>
    request(
      '/api/v1/evidence/upload-url',
      {
        method: 'POST',
        body: JSON.stringify({
          session_id: sessionId,
          student_id: studentId,
          kind,
          extension: 'jpg'
        })
      },
      token
    ),

  /** Se registra una vez; si el estudiante lo solicita, la API permite reemplazarla. */
  registerReferenceFace: (storagePath: string, token?: string): Promise<{ storage_path: string }> =>
    request(
      '/api/v1/me/reference-face',
      { method: 'POST', body: JSON.stringify({ storage_path: storagePath }) },
      token
    ),

  /** 202: trabajo encolado; no significa que el rostro haya coincidido. */
  requestIdentityCheck: (
    sessionId: string,
    capturePath: string,
    token?: string
  ): Promise<Participant> =>
    request(
      `/api/v1/exam/${sessionId}/identity/check`,
      { method: 'POST', body: JSON.stringify({ capture_path: capturePath }) },
      token
    ),

  saveAnswers: (sessionId: string, answers: NewAnswer[], token?: string): Promise<Answer[]> =>
    request(
      `/api/v1/exam/${sessionId}/answers`,
      { method: 'PUT', body: JSON.stringify({ answers }) },
      token
    ),

  myAnswers: (sessionId: string, token?: string): Promise<Answer[]> =>
    request(`/api/v1/exam/${sessionId}/answers`, undefined, token),

  submitExam: (sessionId: string, token?: string): Promise<Participant> =>
    request(`/api/v1/exam/${sessionId}/submit`, { method: 'POST' }, token),

  listParticipants: (sessionId: string, token?: string): Promise<Participant[]> =>
    request(`/api/v1/sessions/${sessionId}/participants`, undefined, token),

  reviewIdentity: (
    sessionId: string,
    studentId: string,
    approve: boolean,
    token?: string
  ): Promise<Participant> =>
    request(
      `/api/v1/sessions/${sessionId}/participants/${studentId}/identity`,
      { method: 'POST', body: JSON.stringify({ approve }) },
      token
    ),

  registerEvent: async (evento: NewEvent, token?: string): Promise<EventCreated> => {
    const creado = await request<EventCreated>(
      '/api/v1/events',
      { method: 'POST', body: JSON.stringify(evento) },
      token
    )
    // Si el examen tiene tope, la pantalla del examen muestra las advertencias.
    if (creado.warnings != null && creado.warning_limit != null && typeof window !== 'undefined') {
      window.dispatchEvent(
        new CustomEvent<Advertencias>(EVENTO_ADVERTENCIAS, {
          detail: { advertencias: creado.warnings, tope: creado.warning_limit }
        })
      )
    }
    return creado
  },

  listEvents: (sessionId: string, token?: string): Promise<ProctoringEvent[]> =>
    request(`/api/v1/sessions/${sessionId}/events`, undefined, token),

  listAlerts: (sessionId: string, token?: string): Promise<Alert[]> =>
    request(`/api/v1/sessions/${sessionId}/alerts`, undefined, token)
}

/**
 * Un examen del panel, con la forma que espera la sala de espera.
 *
 * Desde el panel el estudiante vuelve a la sala sin haber tecleado el código, y
 * la sala se pensó para lo que devuelve `joinExam`. Son los mismos datos.
 */
export function comoExamenUnido(examen: MyExam): JoinedExam {
  return {
    session_id: examen.session_id,
    title: examen.title,
    description: examen.description,
    starts_at: examen.starts_at,
    ends_at: examen.ends_at,
    duration_minutes: examen.duration_minutes,
    entry_tolerance_minutes: examen.entry_tolerance_minutes,
    can_enter_now: examen.can_enter_now,
    modules: examen.modules,
    watched_modules: examen.watched_modules
  }
}
