/**
 * Lo que se revisa del formulario de examen antes de enviarlo.
 *
 * Son las mismas reglas que aplica la API (`domain/exam_session.py`): aquí solo
 * se adelantan para que el docente vea el problema junto al campo, sin esperar
 * la respuesta. Si cambian allí, cambian aquí.
 */

export const DURACION_MAXIMA = 300
export const TOLERANCIA_MAXIMA = 60
/** Margen para programar un examen «para ya», igual que en la API. */
export const MARGEN_PASADO_MS = 5 * 60 * 1000

export interface DatosExamen {
  titulo: string
  fecha: string
  hora: string
  duracion: number
  tolerancia: number
}

export type CampoExamen = 'titulo' | 'inicio' | 'duracion' | 'tolerancia'
export type ErroresExamen = Partial<Record<CampoExamen, string>>

/**
 * @param comprobarPasado `false` al editar sin tocar la hora: corregir el título
 *   de un examen que ya empezó tiene que seguir siendo posible.
 */
export function revisarExamen(
  datos: DatosExamen,
  ahora: Date = new Date(),
  comprobarPasado = true
): ErroresExamen {
  const errores: ErroresExamen = {}
  const titulo = datos.titulo.trim()
  const utiles = [...titulo].filter((c) => /[\p{L}\p{N}]/u.test(c)).length
  if (!titulo) errores.titulo = 'Escribe el título del examen.'
  else if (utiles < 3) errores.titulo = 'El título debe tener al menos 3 letras o números.'
  else if (titulo.length > 200) errores.titulo = 'El título no puede pasar de 200 caracteres.'

  const inicio = new Date(`${datos.fecha}T${datos.hora}`)
  if (!datos.fecha || !datos.hora || Number.isNaN(inicio.getTime()))
    errores.inicio = 'Elige la fecha y la hora de inicio.'
  else if (comprobarPasado && inicio.getTime() < ahora.getTime() - MARGEN_PASADO_MS)
    errores.inicio = 'Esa fecha y hora ya pasaron: elige una futura.'

  if (!Number.isInteger(datos.duracion) || datos.duracion < 1)
    errores.duracion = 'La duración debe ser un número entero de minutos, mayor que cero.'
  else if (datos.duracion > DURACION_MAXIMA)
    errores.duracion = `La duración no puede pasar de ${DURACION_MAXIMA} minutos (5 horas).`

  if (!Number.isInteger(datos.tolerancia) || datos.tolerancia < 0)
    errores.tolerancia = 'La tolerancia debe ser un número entero de minutos, desde 0.'
  else if (datos.tolerancia > TOLERANCIA_MAXIMA)
    errores.tolerancia = `La tolerancia no puede pasar de ${TOLERANCIA_MAXIMA} minutos.`
  else if (!errores.duracion && datos.tolerancia > datos.duracion)
    errores.tolerancia = 'La tolerancia no puede ser mayor que la duración del examen.'

  return errores
}

/** El primer mensaje, en el orden en que aparecen los campos. */
export function primerError(errores: ErroresExamen): string | undefined {
  return errores.titulo ?? errores.inicio ?? errores.duracion ?? errores.tolerancia
}

/** `AAAA-MM-DD` de hoy en la hora local, para el `min` del campo de fecha. */
export function hoyLocal(ahora: Date = new Date()): string {
  const d = new Date(ahora.getTime() - ahora.getTimezoneOffset() * 60_000)
  return d.toISOString().slice(0, 10)
}
