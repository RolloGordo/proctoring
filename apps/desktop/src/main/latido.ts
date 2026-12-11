import { createHmac } from 'node:crypto'

/**
 * Latido de supervisión (hallazgos AT-19 y AT-20 de las pruebas con agentes).
 *
 * El proceso principal le dice a la API cada 30 s que la app sigue abierta y
 * vigilando. Si deja de llegar mientras el estudiante puede rendir, la API avisa
 * al docente: antes, quien rendía en un navegador fingiendo ser la app, o quien
 * bloqueaba lo que la app mandaba, parecía un estudiante limpio.
 *
 * Sale del proceso principal y no de la web a propósito: la web la controla
 * quien tenga la consola abierta; el proceso principal, no.
 *
 * La firma (`X-Proctoring-Desktop`) usa una clave que va dentro del instalador.
 * No es infalible, quien desarme la app puede sacarla, pero sube el listón de
 * «una línea en la consola» a «desarmar el instalador». La misma cuenta está en
 * `services/api/src/proctoring_api/adapters/outbound/hmac_attestation.py`.
 */

export const INTERVALO_LATIDO_MS = 30_000
const NIL_UUID = '00000000-0000-0000-0000-000000000000'

export function firmaLatido(
  clave: string,
  sessionId: string,
  studentId: string,
  segundos: number
): string {
  const hmac = createHmac('sha256', clave)
    .update(`${sessionId}.${studentId}.${segundos}`)
    .digest('hex')
  return `v1.${segundos}.${hmac}`
}

/** `.../api/v1/events` → `.../api/v1/exam/{id}/heartbeat`. */
export function urlLatido(apiEventsUrl: string, sessionId: string): string {
  const url = new URL(apiEventsUrl)
  if (!url.pathname.endsWith('/events')) {
    throw new Error('PROCTORING_API_URL debe terminar en /api/v1/events')
  }
  url.pathname = url.pathname.replace(/\/events$/, `/exam/${sessionId}/heartbeat`)
  return url.toString()
}

export interface DependenciasLatido {
  apiEventsUrl: string
  clave: string
  contexto: () => { session_id: string; student_id: string }
  token: () => string | null
  /** Tras un 401: renovar la sesión y reintentar una vez. */
  renovar?: () => Promise<boolean>
  ahora?: () => number
  fetch?: typeof fetch
}

/** Manda un latido si hay examen, estudiante y sesión. Devuelve el estado HTTP o `null`. */
export async function latir(deps: DependenciasLatido, reintento = false): Promise<number | null> {
  const { session_id, student_id } = deps.contexto()
  const token = deps.token()
  if (session_id === NIL_UUID || student_id === NIL_UUID || !token || !deps.apiEventsUrl) {
    return null
  }
  const segundos = Math.floor((deps.ahora ?? Date.now)() / 1000)
  const headers: Record<string, string> = { Authorization: `Bearer ${token}` }
  if (deps.clave)
    headers['X-Proctoring-Desktop'] = firmaLatido(deps.clave, session_id, student_id, segundos)
  try {
    const respuesta = await (deps.fetch ?? fetch)(urlLatido(deps.apiEventsUrl, session_id), {
      method: 'POST',
      headers
    })
    // Un token vencido no puede costar un aviso falso de «supervisión cortada».
    if (respuesta.status === 401 && !reintento && deps.renovar && (await deps.renovar())) {
      return latir(deps, true)
    }
    return respuesta.status
  } catch {
    // Sin red: el siguiente latido lo intenta otra vez. Si el corte dura, la API
    // avisa al docente, que es justo lo que tiene que pasar.
    return null
  }
}

/** Empieza a latir cada 30 s. Devuelve cómo pararlo. */
export function empezarLatido(
  deps: DependenciasLatido,
  intervaloMs = INTERVALO_LATIDO_MS
): () => void {
  void latir(deps)
  const temporizador = setInterval(() => void latir(deps), intervaloMs)
  return () => clearInterval(temporizador)
}
