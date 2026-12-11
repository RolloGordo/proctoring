import { describe, expect, it } from 'vitest'
import { normalizarNumero } from './numero'

describe('normalizarNumero', () => {
  it.each([
    ['3,14', '3.14'],
    ['3.14', '3.14'],
    [' 42 ', '42'],
    ['-0,5', '-0.5'],
    ['+7', '7'],
    [',5', '0.5'],
    ['-.5', '-0.5']
  ])('%j -> %j', (entrada, salida) => {
    expect(normalizarNumero(entrada)).toBe(salida)
  })

  it.each(['', 'abc', '3,1,4', '1.000,5', '3..1', '1e5', '--1'])('rechaza %j', (entrada) => {
    expect(normalizarNumero(entrada)).toBeNull()
  })
})
