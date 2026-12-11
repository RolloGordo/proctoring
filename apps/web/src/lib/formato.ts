/** Formato de fechas, duraciones y nombres para la interfaz, que va en español. */

import type {
  DecisionType,
  EventType,
  RiskLevel,
  SessionStatus,
  Severity,
  SupervisionPreset
} from './api'

const LARGA = new Intl.DateTimeFormat('es-PE', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit'
})

const HORA = new Intl.DateTimeFormat('es-PE', {
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit'
})

export function fechaLarga(iso: string): string {
  return LARGA.format(new Date(iso))
}

export function soloHora(iso: string): string {
  return HORA.format(new Date(iso))
}

/**
 * «13:55»: la hora en punto de 24 horas, sin segundos.
 *
 * Para los extremos de la línea de un examen. Cortar `soloHora` a cinco
 * caracteres daba «01:55» para la 1:55 p. m.: perdía el «p. m.» y parecía de
 * madrugada.
 */
const HORA_CORTA = new Intl.DateTimeFormat('es-PE', {
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23'
})

export function horaCorta(iso: string): string {
  return HORA_CORTA.format(new Date(iso))
}

export function duracion(ms: number): string {
  if (ms < 1000) return `${ms} ms`
  if (ms < 60_000) return `${(ms / 1000).toFixed(1)} s`
  const minutos = Math.floor(ms / 60_000)
  const segundos = Math.round((ms % 60_000) / 1000)
  return `${minutos} min ${segundos} s`
}

const PRESETS: Record<SupervisionPreset, string> = {
  basic: 'Básica',
  standard: 'Estándar',
  strict: 'Estricta',
  custom: 'Personalizada'
}

export function nombrePreset(preset: SupervisionPreset): string {
  return PRESETS[preset] ?? preset
}

/** Dónde está un examen respecto a la hora, que es lo que el usuario quiere saber. */
export type EstadoExamen = 'programado' | 'en_curso' | 'terminado' | 'cancelado'

/**
 * El estado real de un examen, calculado con la hora.
 *
 * No se usa el campo `status` que guarda la API: se escribe como "programado" al
 * crear la sesión y nada lo actualiza, así que un examen de ayer seguía
 * diciendo "Programado". La hora es la verdad; el campo guardado es solo un
 * borrador de intención.
 */
export function estadoExamen(
  inicioIso: string,
  duracionMinutos: number,
  ahora: number = Date.now(),
  cancelado = false
): EstadoExamen {
  // Cancelado manda sobre el reloj: un examen retirado no está "en curso" ni
  // "programado" a ninguna hora.
  if (cancelado) return 'cancelado'
  const inicio = new Date(inicioIso).getTime()
  const fin = inicio + duracionMinutos * 60_000
  if (ahora < inicio) return 'programado'
  return ahora <= fin ? 'en_curso' : 'terminado'
}

const ESTADOS_EXAMEN: Record<EstadoExamen, string> = {
  programado: 'Programado',
  en_curso: 'En curso',
  terminado: 'Terminado',
  cancelado: 'Cancelado'
}

export function nombreEstadoExamen(estado: EstadoExamen): string {
  return ESTADOS_EXAMEN[estado]
}

/** "en 5 minutos", "en 3 horas", "en 2 días": cuánto falta para algo. */
export function cuandoEmpieza(ms: number): string {
  const minutos = Math.max(1, Math.ceil(ms / 60_000))
  if (minutos < 60) return `en ${minutos} minuto${minutos === 1 ? '' : 's'}`
  const horas = Math.floor(minutos / 60)
  if (horas < 24) return `en ${horas} hora${horas === 1 ? '' : 's'}`
  const dias = Math.floor(horas / 24)
  return `en ${dias} día${dias === 1 ? '' : 's'}`
}

const ESTADOS: Record<SessionStatus, string> = {
  draft: 'Borrador',
  scheduled: 'Programado',
  in_progress: 'En curso',
  finished: 'Terminado',
  cancelled: 'Cancelado'
}

export function nombreEstado(estado: SessionStatus): string {
  return ESTADOS[estado] ?? estado
}

/**
 * Nombre legible de cada señal.
 *
 * Describe lo observado, nunca lo interpreta: el sistema es un auditor, no un
 * juez. Dice "salió de la ventana", no "hizo trampa".
 */
const EVENTOS: Record<EventType, string> = {
  focus_lost: 'Salió de la ventana',
  copy_attempt: 'Intento de copiar',
  gaze_away: 'Mirada fuera de pantalla',
  face_absent: 'Rostro no detectado',
  extra_person: 'Otra persona en cámara',
  extra_display: 'Monitor adicional',
  suspicious_process: 'Aplicación sospechosa',
  screen_share: 'Pantalla compartida',
  speech_detected: 'Voz detectada',
  prohibited_object: 'Objeto no permitido',
  framing_lost: 'Encuadre insuficiente',
  identity_check: 'Verificación de identidad',
  supervision_lost: 'Supervisión interrumpida'
}

export function nombreEvento(tipo: EventType): string {
  return EVENTOS[tipo] ?? tipo
}

/**
 * Nombre de cada decisión, con lo que significa.
 *
 * Las tres son igual de legítimas. «Descartar» no es un premio ni «Confirmar» un
 * castigo: el sistema no debe empujar al docente hacia ninguna.
 */
export const DECISIONES: Record<DecisionType, { nombre: string; detalle: string }> = {
  confirmed: {
    nombre: 'Confirmar',
    detalle: 'Revisé la evidencia y confirmo que hubo una infracción.'
  },
  dismissed: {
    nombre: 'Descartar',
    detalle: 'Revisé la evidencia y las señales tienen otra explicación.'
  },
  retake: {
    nombre: 'Repetir el examen',
    detalle: 'No confirmo ni descarto: le doy otra oportunidad.'
  }
}

/**
 * La decisión como **estado** («Descartado»), para tablas e historial. Los
 * nombres de `DECISIONES` son verbos porque se eligen («Descartar»); mostrados
 * como estado en Entregas parecían un botón (hallazgo AD-09).
 */
const ESTADOS_DECISION: Record<DecisionType, string> = {
  confirmed: 'Confirmado',
  dismissed: 'Descartado',
  retake: 'Repetirá el examen'
}

export function nombreDecision(decision: DecisionType): string {
  return ESTADOS_DECISION[decision]
}

/**
 * «1 pregunta», «2 preguntas», «0 preguntas». Antes se pegaba la «s» a mano y
 * aparecía «1 preguntas» o «los 1 banco» (hallazgo AD-08).
 */
export function cantidad(n: number, singular: string, plural = `${singular}s`): string {
  return `${n.toLocaleString('es-PE')} ${n === 1 ? singular : plural}`
}

/** Puntaje corto: «1 pt», «0 pts», «2.5 pts» (nunca «0.0 pts» ni «1 pts»). */
export function puntos(n: number | string | null | undefined): string {
  const valor = Number(n ?? 0)
  const texto = (Number.isFinite(valor) ? valor : 0).toLocaleString('es-PE', { maximumFractionDigits: 2 })
  return `${texto} ${valor === 1 ? 'pt' : 'pts'}`
}

const NIVELES: Record<RiskLevel, string> = { low: 'Bajo', medium: 'Medio', high: 'Alto' }

export function nombreNivel(nivel: RiskLevel): string {
  return NIVELES[nivel]
}

const SEVERIDADES: Record<Severity, string> = { low: 'Baja', medium: 'Media', high: 'Alta' }

/**
 * «Alta», «Media», «Baja»: la severidad de una señal o una alerta, en
 * español. Antes varias pantallas imprimían el valor tal cual («medium»,
 * «high») y la sesión en vivo llamaba «Media» a todo lo que no era alta,
 * también a las bajas.
 */
export function nombreSeveridad(severidad: Severity): string {
  return SEVERIDADES[severidad]
}

/**
 * Lo más útil de los metadatos de una señal, en una frase.
 *
 * Los metadatos son un objeto libre; aquí solo se leen las claves que el sistema
 * documenta, y lo demás se ignora en vez de mostrarse a medias.
 */
export function detalleEvento(metadatos: Record<string, unknown>): string {
  // supervision_lost (AT-19/AT-20): la registra la API cuando la app deja de latir.
  if (metadatos.reason === 'no_heartbeat') {
    return 'La aplicación de escritorio nunca envió señales de vida'
  }
  if (metadatos.reason === 'heartbeat_stopped') {
    return 'La aplicación de escritorio dejó de enviar señales de vida'
  }
  if (typeof metadatos.shortcut === 'string') {
    return `Atajo ${metadatos.shortcut} bloqueado`
  }
  if (typeof metadatos.object_name === 'string') {
    const confianza =
      typeof metadatos.score === 'number'
        ? ` (${Math.round(metadatos.score * 100)}% de confianza)`
        : ''
    return `${metadatos.object_name}${confianza}`
  }
  if (typeof metadatos.process_name === 'string') {
    const categoria =
      typeof metadatos.category === 'string' ? ` · ${metadatos.category.replaceAll('_', ' ')}` : ''
    return `${metadatos.process_name}${categoria}`
  }
  if (typeof metadatos.display_count === 'number') {
    return `${metadatos.display_count} monitores conectados`
  }
  if (typeof metadatos.faces_detected === 'number') {
    if (metadatos.faces_detected === 0) return 'No se detectó ningún rostro'
    if (
      typeof metadatos.min_faces === 'number' &&
      metadatos.faces_detected >= metadatos.min_faces
    ) {
      return `${metadatos.faces_detected} rostros detectados`
    }
    if (
      typeof metadatos.yaw_deg === 'number' &&
      typeof metadatos.threshold_deg === 'number' &&
      Math.abs(metadatos.yaw_deg) > metadatos.threshold_deg
    ) {
      return `Giro de cabeza ${Math.round(Math.abs(metadatos.yaw_deg))}° (umbral ${metadatos.threshold_deg}°)`
    }
    if (
      typeof metadatos.pitch_deg === 'number' &&
      typeof metadatos.pitch_threshold_deg === 'number' &&
      Math.abs(metadatos.pitch_deg) > metadatos.pitch_threshold_deg
    ) {
      return `Inclinación de cabeza ${Math.round(Math.abs(metadatos.pitch_deg))}° (umbral ${metadatos.pitch_threshold_deg}°)`
    }
  }
  if (typeof metadatos.audio_evidence_error === 'string') {
    return 'Voz detectada; audio no disponible para revisar'
  }
  if (typeof metadatos.capture_error === 'string') {
    const causas: Record<string, string> = {
      capture_timeout: 'La captura tardó demasiado.',
      upload_failed: 'No se pudo subir la captura.',
      no_jpeg: 'La cámara no produjo una imagen.'
    }
    return causas[metadatos.capture_error] ?? 'La captura no está disponible.'
  }
  return ''
}

/** Una nota con hasta dos decimales, con el punto decimal de es-PE: «15», «12.5», «17.25». */
export function formatearNota(score: number): string {
  return new Intl.NumberFormat('es-PE', { maximumFractionDigits: 2 }).format(score)
}
