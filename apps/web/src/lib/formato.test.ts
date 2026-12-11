import { describe, expect, it } from 'vitest'
import {
  cantidad,
  cuandoEmpieza,
  detalleEvento,
  estadoExamen,
  horaCorta,
  nombreDecision,
  nombreSeveridad,
  puntos
} from './formato'
import { inicioSegunRol } from './rutas'

const INICIO = '2026-10-05T15:00:00.000Z'
const T = new Date(INICIO).getTime()
const MIN = 60_000

describe('estadoExamen', () => {
  it('antes de la hora de inicio está programado', () => {
    expect(estadoExamen(INICIO, 60, T - MIN)).toBe('programado')
  })

  it('justo al empezar ya está en curso', () => {
    expect(estadoExamen(INICIO, 60, T)).toBe('en_curso')
  })

  it('durante la ventana está en curso, y el último minuto todavía cuenta', () => {
    expect(estadoExamen(INICIO, 60, T + 30 * MIN)).toBe('en_curso')
    expect(estadoExamen(INICIO, 60, T + 60 * MIN)).toBe('en_curso')
  })

  it('pasada la duración está terminado', () => {
    // Era el bug: un examen de ayer seguia diciendo "Programado".
    expect(estadoExamen(INICIO, 60, T + 61 * MIN)).toBe('terminado')
    expect(estadoExamen(INICIO, 60, T + 24 * 60 * MIN)).toBe('terminado')
  })
})

describe('cuandoEmpieza', () => {
  it('habla en minutos, horas y días con su plural', () => {
    expect(cuandoEmpieza(1 * MIN)).toBe('en 1 minuto')
    expect(cuandoEmpieza(5 * MIN)).toBe('en 5 minutos')
    expect(cuandoEmpieza(60 * MIN)).toBe('en 1 hora')
    expect(cuandoEmpieza(3 * 60 * MIN)).toBe('en 3 horas')
    expect(cuandoEmpieza(24 * 60 * MIN)).toBe('en 1 día')
    expect(cuandoEmpieza(48 * 60 * MIN)).toBe('en 2 días')
  })

  it('redondea hacia arriba y nunca dice cero minutos', () => {
    expect(cuandoEmpieza(10_000)).toBe('en 1 minuto')
    expect(cuandoEmpieza(0)).toBe('en 1 minuto')
  })
})

describe('detalleEvento', () => {
  it('explica cuando una señal se guardo sin su captura', () => {
    expect(detalleEvento({ capture_error: 'capture_timeout' })).toBe('La captura tardó demasiado.')
    expect(detalleEvento({ capture_error: 'upload_failed' })).toBe('No se pudo subir la captura.')
    expect(detalleEvento({ capture_error: 'no_jpeg' })).toBe('La cámara no produjo una imagen.')
  })

  it('no revela valores tecnicos desconocidos', () => {
    expect(detalleEvento({ capture_error: 'unexpected' })).toBe('La captura no está disponible.')
  })
})

describe('inicioSegunRol', () => {
  it('lleva a cada rol a su panel', () => {
    expect(inicioSegunRol('teacher')).toBe('/docente')
    expect(inicioSegunRol('student')).toBe('/estudiante')
  })

  it('sin rol vuelve a la portada y no adivina un panel', () => {
    expect(inicioSegunRol(undefined)).toBe('/')
  })
})

describe('horaCorta', () => {
  it('da la hora de 24 horas, sin el «p. m.» que se perdía al cortar', () => {
    // Construida con la hora local: la prueba no depende de la zona horaria.
    expect(horaCorta(new Date(2026, 10, 3, 13, 55).toISOString())).toBe('13:55')
    expect(horaCorta(new Date(2026, 10, 3, 9, 5).toISOString())).toBe('09:05')
  })
})

describe('nombreSeveridad', () => {
  it('nombra las tres en español, también la baja', () => {
    expect(nombreSeveridad('high')).toBe('Alta')
    expect(nombreSeveridad('medium')).toBe('Media')
    expect(nombreSeveridad('low')).toBe('Baja')
  })
})

describe('cantidad y puntos (AD-08)', () => {
  it('usa el singular solo con 1', () => {
    expect(cantidad(1, 'pregunta')).toBe('1 pregunta')
    expect(cantidad(0, 'pregunta')).toBe('0 preguntas')
    expect(cantidad(3, 'señal', 'señales')).toBe('3 señales')
  })

  it('escribe los puntos sin «0.0» ni «1 pts»', () => {
    expect(puntos(0)).toBe('0 pts')
    expect(puntos('0.0')).toBe('0 pts')
    expect(puntos(1)).toBe('1 pt')
    expect(puntos(2.5)).toBe('2.5 pts')
    expect(puntos(undefined)).toBe('0 pts')
  })
})

describe('nombreDecision (AD-09)', () => {
  it('muestra la decisión como estado, no como verbo', () => {
    expect(nombreDecision('dismissed')).toBe('Descartado')
    expect(nombreDecision('confirmed')).toBe('Confirmado')
  })
})

describe('supervisión interrumpida (AT-19/AT-20)', () => {
  it('explica por qué se cortó', () => {
    expect(detalleEvento({ reason: 'no_heartbeat' })).toMatch(/nunca envió/)
    expect(detalleEvento({ reason: 'heartbeat_stopped' })).toMatch(/dejó de enviar/)
  })
})
