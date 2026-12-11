import { createHmac } from 'node:crypto'
import { describe, expect, it, vi } from 'vitest'
import { firmaLatido, latir, urlLatido } from './latido'

const SESION = '3f1a7c20-9b4e-4d2a-8f6c-1e2d3a4b5c60'
const ESTUDIANTE = '7b2e4d10-5c6f-4a8b-9d0e-2f3a4b5c6d71'
const NIL = '00000000-0000-0000-0000-000000000000'

describe('latido de supervisión (AT-19/AT-20)', () => {
  it('firma igual que la API: HMAC-SHA256 de sesión.estudiante.segundos', () => {
    const esperado = createHmac('sha256', 'clave')
      .update(`${SESION}.${ESTUDIANTE}.1700000000`)
      .digest('hex')

    expect(firmaLatido('clave', SESION, ESTUDIANTE, 1700000000)).toBe(`v1.1700000000.${esperado}`)
  })

  it('arma la URL del latido a partir de la de eventos', () => {
    expect(urlLatido('https://api.proctoring-upao.me/api/v1/events', SESION)).toBe(
      `https://api.proctoring-upao.me/api/v1/exam/${SESION}/heartbeat`
    )
  })

  it('manda el token y la firma', async () => {
    const fetchMock = vi.fn(async () => new Response('{"client":"desktop"}', { status: 200 }))

    const estado = await latir({
      apiEventsUrl: 'http://localhost:8000/api/v1/events',
      clave: 'clave',
      contexto: () => ({ session_id: SESION, student_id: ESTUDIANTE }),
      token: () => 'token-real',
      ahora: () => 1_700_000_000_000,
      fetch: fetchMock as unknown as typeof fetch
    })

    expect(estado).toBe(200)
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit]
    expect(url).toBe(`http://localhost:8000/api/v1/exam/${SESION}/heartbeat`)
    const headers = new Headers(init.headers)
    expect(headers.get('Authorization')).toBe('Bearer token-real')
    expect(headers.get('X-Proctoring-Desktop')).toBe(
      firmaLatido('clave', SESION, ESTUDIANTE, 1_700_000_000)
    )
  })

  it('sin examen o sin sesión no manda nada', async () => {
    const fetchMock = vi.fn()
    const base = {
      apiEventsUrl: 'http://localhost:8000/api/v1/events',
      clave: '',
      fetch: fetchMock as unknown as typeof fetch
    }

    expect(
      await latir({
        ...base,
        contexto: () => ({ session_id: NIL, student_id: ESTUDIANTE }),
        token: () => 't'
      })
    ).toBeNull()
    expect(
      await latir({
        ...base,
        contexto: () => ({ session_id: SESION, student_id: ESTUDIANTE }),
        token: () => null
      })
    ).toBeNull()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('sin red no rompe: el siguiente latido lo vuelve a intentar', async () => {
    const estado = await latir({
      apiEventsUrl: 'http://localhost:8000/api/v1/events',
      clave: '',
      contexto: () => ({ session_id: SESION, student_id: ESTUDIANTE }),
      token: () => 't',
      fetch: (async () => {
        throw new TypeError('fetch failed')
      }) as unknown as typeof fetch
    })

    expect(estado).toBeNull()
  })

  it('con el token vencido renueva la sesión y reintenta una vez', async () => {
    let token = 'vencido'
    const fetchMock = vi.fn(async (_url: string, init?: RequestInit) =>
      new Headers(init?.headers).get('Authorization') === 'Bearer nuevo'
        ? new Response('{}', { status: 200 })
        : new Response(null, { status: 401 })
    )

    const estado = await latir({
      apiEventsUrl: 'http://localhost:8000/api/v1/events',
      clave: '',
      contexto: () => ({ session_id: SESION, student_id: ESTUDIANTE }),
      token: () => token,
      renovar: async () => {
        token = 'nuevo'
        return true
      },
      fetch: fetchMock as unknown as typeof fetch
    })

    expect(estado).toBe(200)
    expect(fetchMock).toHaveBeenCalledTimes(2)
  })
})
