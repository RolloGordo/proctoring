import { describe, expect, it } from 'vitest'
import { revisarRegistro, type DatosRegistro } from './registro'

const BASE: DatosRegistro = {
  nombre: 'Ana Torres',
  correo: 'ana@upao.edu.pe',
  clave: 'clave1234',
  confirmacion: 'clave1234',
  rol: 'student',
  codigo: '000123456'
}

describe('revisarRegistro', () => {
  it('acepta datos correctos', () => {
    expect(revisarRegistro(BASE)).toEqual({})
  })

  it('acepta tildes, ñ y guiones en el nombre', () => {
    expect(revisarRegistro({ ...BASE, nombre: "José Ñañez-O'Brien" })).toEqual({})
  })

  it.each([
    ['', /nombre completo/],
    ['...', /letras/],
    ['Ana 123', /letras/],
    ['Ana', /apellido/]
  ])('rechaza el nombre %j', (nombre, mensaje) => {
    expect(revisarRegistro({ ...BASE, nombre }).nombre).toMatch(mensaje)
  })

  it.each(['ana', 'ana@upao', 'a b@upao.edu.pe'])('rechaza el correo %j', (correo) => {
    expect(revisarRegistro({ ...BASE, correo }).correo).toBeDefined()
  })

  it.each([
    ['corta1', /8 caracteres/],
    ['soloLetras', /letra y un número/],
    ['12345678', /letra y un número/],
    [' clave1234', /espacios/]
  ])('rechaza la contraseña %j', (clave, mensaje) => {
    expect(revisarRegistro({ ...BASE, clave, confirmacion: clave }).clave).toMatch(mensaje)
  })

  it('avisa si la confirmación no coincide', () => {
    expect(revisarRegistro({ ...BASE, confirmacion: 'otra1234' }).confirmacion).toMatch(
      /no coinciden/
    )
  })

  it('el código es opcional pero, si va, son solo dígitos', () => {
    expect(revisarRegistro({ ...BASE, codigo: '' }).codigo).toBeUndefined()
    expect(revisarRegistro({ ...BASE, codigo: 'ABC123' }).codigo).toMatch(/solo números/)
  })

  it('al docente no se le pide código', () => {
    expect(revisarRegistro({ ...BASE, rol: 'teacher', codigo: 'xx' }).codigo).toBeUndefined()
  })
})
