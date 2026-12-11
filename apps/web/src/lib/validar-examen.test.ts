import { describe, expect, it } from 'vitest'
import { hoyLocal, primerError, revisarExamen, type DatosExamen } from './validar-examen'

const AHORA = new Date('2026-12-10T15:00:00')
const BASE: DatosExamen = {
  titulo: 'Parcial',
  fecha: '2026-12-11',
  hora: '10:00',
  duracion: 90,
  tolerancia: 10
}

describe('revisarExamen', () => {
  it('acepta un examen correcto', () => {
    expect(revisarExamen(BASE, AHORA)).toEqual({})
  })

  it.each(['...', '. . .', '-', 'a.', '¿?'])('rechaza el título %j', (titulo) => {
    expect(revisarExamen({ ...BASE, titulo }, AHORA).titulo).toMatch(/3 letras o números/)
  })

  it('pide título cuando está vacío', () => {
    expect(revisarExamen({ ...BASE, titulo: '   ' }, AHORA).titulo).toBe(
      'Escribe el título del examen.'
    )
  })

  it('rechaza una fecha pasada pero acepta «ahora»', () => {
    expect(revisarExamen({ ...BASE, fecha: '2026-12-09' }, AHORA).inicio).toMatch(/ya pasaron/)
    expect(
      revisarExamen({ ...BASE, fecha: '2026-12-10', hora: '15:00' }, AHORA).inicio
    ).toBeUndefined()
  })

  it('no mira el pasado al editar sin cambiar la hora', () => {
    expect(revisarExamen({ ...BASE, fecha: '2026-12-01' }, AHORA, false).inicio).toBeUndefined()
  })

  it.each([
    [-5, /mayor que cero/],
    [0, /mayor que cero/],
    [1.5, /entero/],
    [301, /300/]
  ])('rechaza la duración %d', (duracion, mensaje) => {
    expect(revisarExamen({ ...BASE, duracion }, AHORA).duracion).toMatch(mensaje)
  })

  it.each([
    [-1, /desde 0/],
    [100, /60/]
  ])('rechaza la tolerancia %d', (tolerancia, mensaje) => {
    expect(revisarExamen({ ...BASE, tolerancia }, AHORA).tolerancia).toMatch(mensaje)
  })

  it('no deja una tolerancia mayor que la duración', () => {
    expect(revisarExamen({ ...BASE, duracion: 20, tolerancia: 30 }, AHORA).tolerancia).toMatch(
      /mayor que la duración/
    )
  })

  it('devuelve el primer error en el orden de los campos', () => {
    expect(primerError(revisarExamen({ ...BASE, titulo: '..', duracion: -1 }, AHORA))).toMatch(
      /título/
    )
  })

  it('da la fecha de hoy en hora local', () => {
    expect(hoyLocal(AHORA)).toBe('2026-12-10')
  })
})
