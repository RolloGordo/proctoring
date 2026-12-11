/**
 * Lo que se revisa del formulario de registro antes de enviarlo.
 *
 * Mismas reglas que `services/api/.../domain/account.py`. Se adelantan aquí
 * para que cada error salga junto a su campo; la API vuelve a revisarlo todo.
 */

export type Rol = 'teacher' | 'student'

export interface DatosRegistro {
  nombre: string
  correo: string
  clave: string
  confirmacion: string
  rol: Rol
  codigo: string
}

export type CampoRegistro = 'nombre' | 'correo' | 'clave' | 'confirmacion' | 'codigo'
export type ErroresRegistro = Partial<Record<CampoRegistro, string>>

const CORREO = /^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$/
const NOMBRE = /^[\p{L}]+(?:[ '-][\p{L}]+)*$/u
const CODIGO = /^\d{6,12}$/

export function revisarRegistro(d: DatosRegistro): ErroresRegistro {
  const e: ErroresRegistro = {}
  const nombre = d.nombre.trim().split(/\s+/).join(' ')
  if (!nombre) e.nombre = 'Escribe tu nombre completo.'
  else if (nombre.length < 3 || nombre.length > 120)
    e.nombre = 'El nombre debe tener entre 3 y 120 caracteres.'
  else if (!NOMBRE.test(nombre))
    e.nombre = 'El nombre solo puede tener letras, espacios, guiones y apóstrofos.'
  else if (nombre.split(' ').length < 2) e.nombre = 'Escribe tu nombre y al menos un apellido.'

  const correo = d.correo.trim()
  if (!correo) e.correo = 'Escribe tu correo.'
  else if (!CORREO.test(correo))
    e.correo = 'Ese correo no está completo: revisa que tenga @ y el dominio.'

  if (!d.clave) e.clave = 'Escribe una contraseña.'
  else if (d.clave.length < 8) e.clave = 'La contraseña debe tener al menos 8 caracteres.'
  else if (new TextEncoder().encode(d.clave).length > 72)
    e.clave = 'La contraseña no puede pasar de 72 caracteres.'
  else if (!/\p{L}/u.test(d.clave) || !/\d/.test(d.clave))
    e.clave = 'La contraseña debe tener al menos una letra y un número.'
  else if (d.clave.trim() !== d.clave)
    e.clave = 'La contraseña no puede empezar ni terminar con espacios.'

  if (!e.clave && d.confirmacion !== d.clave) e.confirmacion = 'Las contraseñas no coinciden.'

  const codigo = d.codigo.replace(/\s/g, '')
  if (d.rol === 'student' && codigo && !CODIGO.test(codigo))
    e.codigo = 'El código de estudiante debe tener solo números (de 6 a 12 dígitos).'
  return e
}

/** El orden de los campos en pantalla: el foco va al primero que falla. */
export const ORDEN: CampoRegistro[] = ['nombre', 'correo', 'clave', 'confirmacion', 'codigo']
