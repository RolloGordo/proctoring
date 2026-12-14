import {
  DURACION_MAXIMA,
  TOLERANCIA_MAXIMA,
  hoyLocal,
  primerError,
  revisarExamen
} from '../lib/validar-examen'
import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import {
  api,
  type Course,
  type QuestionBank,
  type SupervisionModule,
  type SupervisionPreset
} from '../lib/api'
import { useAuth } from '../lib/auth-context'
import { MODULOS_DE_PRESET, comoModulosElegidos } from '../lib/modulos'
import { SelectorModulos } from '../components/SelectorModulos'

/**
 * Qué vigila cada nivel. El texto sale de `PRESET_MODULES` en el dominio de la
 * API: si allí cambian los módulos, hay que actualizar esta descripción.
 */
const PRESETS: Array<{ valor: SupervisionPreset; nombre: string; detalle: string }> = [
  {
    valor: 'basic',
    nombre: 'Básica',
    detalle: 'Identidad y salida de la ventana del examen.'
  },
  {
    valor: 'standard',
    nombre: 'Estándar',
    detalle: 'Añade copiar/pegar, monitores, mirada, persona extra y detección de celulares.'
  },
  {
    valor: 'strict',
    nombre: 'Estricta',
    detalle:
      'Añade reverificación de identidad, voces externas, consulta a IA por voz, captura de pantalla y monitoreo en vivo.'
  },
  {
    valor: 'custom',
    nombre: 'Personalizada',
    detalle: 'Eliges tú los módulos, uno por uno.'
  }
]

export function NuevaSesion({
  comoPanel = false,
  cursoInicialId,
  onCerrar
}: {
  comoPanel?: boolean
  cursoInicialId?: string
  onCerrar?: () => void
} = {}) {
  const { token } = useAuth()
  const navegar = useNavigate()
  const [searchParams] = useSearchParams()
  const bancoInicialId = searchParams.get('banco')
  const [titulo, setTitulo] = useState('')
  const [inicio, setInicio] = useState(inicioPorDefecto)
  const [duracion, setDuracion] = useState(90)
  const [tolerancia, setTolerancia] = useState(10)
  const [guardarCodigo, setGuardarCodigo] = useState(false)
  const [mostrarRespuestasCorrectas, setMostrarRespuestasCorrectas] = useState(false)
  const [preset, setPreset] = useState<SupervisionPreset>('standard')
  // Lo que se elige con «Personalizada». Empieza con lo del nivel que estaba
  // marcado: casi siempre se quiere ajustar uno, no partir de cero.
  const [modulos, setModulos] = useState<Set<SupervisionModule>>(
    () => new Set(MODULOS_DE_PRESET.standard)
  )
  const [descripcion, setDescripcion] = useState('')
  const [cursos, setCursos] = useState<Course[]>([])
  const [cargandoCursos, setCargandoCursos] = useState(true)
  const [errorCursos, setErrorCursos] = useState<string>()
  const [reintentoCursos, setReintentoCursos] = useState(0)
  const [cursoId, setCursoId] = useState(() => cursoInicialId ?? searchParams.get('curso') ?? '')
  const [bancos, setBancos] = useState<QuestionBank[]>([])
  const [cargandoBancos, setCargandoBancos] = useState(true)
  const [errorBancos, setErrorBancos] = useState<string>()
  const [reintentoBancos, setReintentoBancos] = useState(0)
  const [elegidos, setElegidos] = useState<string[]>([])
  const [cuantas, setCuantas] = useState('')
  const [error, setError] = useState<string>()
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    if (!comoPanel) return
    const overflowAnterior = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    const alPresionarTecla = (evento: KeyboardEvent): void => {
      if (evento.key === 'Escape') onCerrar?.()
    }
    window.addEventListener('keydown', alPresionarTecla)
    return () => {
      document.body.style.overflow = overflowAnterior
      window.removeEventListener('keydown', alPresionarTecla)
    }
  }, [comoPanel, onCerrar])

  useEffect(() => {
    let cancelado = false
    api
      .listCourses(token)
      .then((datos) => {
        if (cancelado) return
        setCursos(datos)
        setErrorCursos(undefined)
      })
      .catch((fallo: Error) => !cancelado && setErrorCursos(fallo.message))
      .finally(() => !cancelado && setCargandoCursos(false))
    return () => {
      cancelado = true
    }
  }, [token, reintentoCursos])

  useEffect(() => {
    let cancelado = false
    api
      .listBanks(token)
      .then((datos) => {
        if (cancelado) return
        setBancos(datos)
        if (
          bancoInicialId &&
          datos.some((banco) => banco.id === bancoInicialId && banco.question_count > 0)
        ) {
          setElegidos((actuales) =>
            actuales.includes(bancoInicialId) ? actuales : [...actuales, bancoInicialId]
          )
        }
        setErrorBancos(undefined)
      })
      .catch((fallo: Error) => !cancelado && setErrorBancos(fallo.message))
      .finally(() => !cancelado && setCargandoBancos(false))
    return () => {
      cancelado = true
    }
  }, [token, reintentoBancos, bancoInicialId])

  const disponibles = bancos
    .filter((b) => elegidos.includes(b.id))
    .reduce((suma, b) => suma + b.question_count, 0)

  function alternar(bankId: string): void {
    setElegidos((previos) =>
      previos.includes(bankId) ? previos.filter((i) => i !== bankId) : [...previos, bankId]
    )
  }

  async function enviar(evento: FormEvent): Promise<void> {
    evento.preventDefault()
    setError(undefined)
    // Mismas reglas que la API: fecha futura, título con letras, límites de minutos.
    const problema = primerError(
      revisarExamen({ titulo, fecha: inicio.fecha, hora: inicio.hora, duracion, tolerancia })
    )
    if (problema) {
      setError(problema)
      return
    }
    if (preset === 'custom' && modulos.size === 0) {
      setError('Elige al menos un módulo de supervisión, o un nivel ya armado.')
      return
    }
    setEnviando(true)
    try {
      const sesion = await api.createSession(
        {
          title: titulo.trim(),
          // El input datetime-local da hora local sin zona; la API exige UTC.
          starts_at: new Date(`${inicio.fecha}T${inicio.hora}`).toISOString(),
          duration_minutes: duracion,
          entry_tolerance_minutes: tolerancia,
          preset,
          ...(preset === 'custom' ? { modules: comoModulosElegidos(modulos) } : {}),
          description: descripcion.trim() || null,
          course_id: cursoId || null,
          // Vacío significa "todas las del banco".
          question_pool_size: cuantas ? Number(cuantas) : null,
          reveal_code_at_start: guardarCodigo,
          show_answers_after_submission: mostrarRespuestasCorrectas
        },
        token
      )

      // Los bancos se atan después porque el examen tiene que existir primero.
      // Si uno falla, el examen ya está creado: se avisa y se deja al docente en
      // la pantalla del examen, donde puede atarlos a mano, en vez de perderlo.
      const fallidos: string[] = []
      for (const bankId of elegidos) {
        try {
          await api.attachBank(sesion.id, bankId, token)
        } catch {
          fallidos.push(bancos.find((b) => b.id === bankId)?.name ?? bankId)
        }
      }

      if (fallidos.length > 0) {
        navegar(`/sesiones/${sesion.id}/editar`, {
          state: {
            aviso:
              `El examen se creó, pero no se pudieron asociar estos bancos: ${fallidos.join(', ')}. ` +
              'Asócialos desde «Bancos de preguntas» en el examen antes de compartir el código.'
          }
        })
        return
      }

      if (elegidos.length === 0) {
        navegar(`/sesiones/${sesion.id}/editar`, {
          state: {
            aviso:
              'El examen está creado. Añade y guarda sus preguntas antes de compartir el código de acceso.'
          }
        })
        return
      }

      navegar(`/sesiones/${sesion.id}/editar`)
    } catch (fallo) {
      setError(fallo instanceof Error ? fallo.message : 'No se pudo crear el examen')
      setEnviando(false)
    }
  }

  function reintentarCursos(): void {
    setCargandoCursos(true)
    setErrorCursos(undefined)
    setReintentoCursos((valor) => valor + 1)
  }

  function reintentarBancos(): void {
    setCargandoBancos(true)
    setErrorBancos(undefined)
    setReintentoBancos((valor) => valor + 1)
  }

  const elegido = PRESETS.find((p) => p.valor === preset)
  const demasiadas = Boolean(cuantas) && Number(cuantas) > disponibles && disponibles > 0
  const cursoPorId = new Map(cursos.map((curso) => [curso.id, curso]))
  const cursoSeleccionado = cursoPorId.get(cursoId)
  const bancosOrdenados = [...bancos].sort((a, b) => {
    const prioridad = (banco: QuestionBank): number =>
      banco.course_id === cursoId && cursoId ? 0 : banco.course_id === null ? 1 : 2
    return prioridad(a) - prioridad(b)
  })

  return (
    <>
      {comoPanel && (
        <button
          type="button"
          className="drawer-fondo"
          aria-label="Cerrar creación del examen"
          onClick={onCerrar}
        />
      )}
      <div
        className={comoPanel ? 'drawer-examen' : undefined}
        role={comoPanel ? 'dialog' : undefined}
        aria-modal={comoPanel ? true : undefined}
        aria-labelledby={comoPanel ? 'titulo-drawer-examen' : undefined}
      >
        <div className="encabezado-pagina">
          <div>
            <h1 id={comoPanel ? 'titulo-drawer-examen' : undefined}>Crear examen</h1>
            <p className="subtitulo">
              {cursoSeleccionado
                ? `Para ${cursoSeleccionado.name}${cursoSeleccionado.section ? ` · sección ${cursoSeleccionado.section}` : ''}. `
                : ''}
              Completa los datos y las preguntas; al final obtendrás un código de acceso.
            </p>
          </div>
          {comoPanel && (
            <button type="button" className="boton boton-secundario" onClick={onCerrar}>
              Cerrar
            </button>
          )}
        </div>

        <div className="tarjeta formulario-nuevo-examen">
          <div className="tarjeta-cuerpo">
            <form onSubmit={(e) => void enviar(e)} noValidate>
              {error && (
                <p className="aviso" role="alert">
                  {error}
                </p>
              )}

              <section className="bloque">
                <h2>1. Datos básicos</h2>
              </section>
              <label className="campo">
                <span>Título del examen (obligatorio)</span>
                <input
                  value={titulo}
                  onChange={(e) => setTitulo(e.target.value)}
                  maxLength={200}
                  required
                />
              </label>

              <label className="campo">
                <span>Curso {cursoId ? '(seleccionado)' : '(opcional)'}</span>
                {cursos.length > 0 ? (
                  <select value={cursoId} onChange={(e) => setCursoId(e.target.value)}>
                    <option value="">Sin curso</option>
                    {cursos.map((curso) => (
                      <option key={curso.id} value={curso.id}>
                        {curso.name}
                        {curso.section ? ` — sección ${curso.section}` : ''}
                      </option>
                    ))}
                  </select>
                ) : (
                  <span className="ayuda">
                    {cargandoCursos
                      ? 'Cargando cursos…'
                      : errorCursos
                        ? 'No se pudieron cargar los cursos; puedes reintentar o continuar sin asociar uno.'
                        : 'No tienes cursos todavía. Puedes crear un examen independiente o crear un curso primero.'}
                  </span>
                )}
                {!cargandoCursos && !errorCursos && cursos.length === 0 && (
                  <span className="ayuda">
                    <Link to="/cursos">Crear un curso</Link>
                  </span>
                )}
                {errorCursos && (
                  <span className="fila">
                    <span className="ayuda" role="alert">
                      {errorCursos}
                    </span>
                    <button
                      type="button"
                      className="boton boton-secundario"
                      onClick={reintentarCursos}
                    >
                      Reintentar cursos
                    </button>
                  </span>
                )}
                {cursos.length > 0 && (
                  <span className="ayuda">
                    Asociarlo ayuda a organizar los exámenes; los estudiantes aún necesitan el
                    código para ingresar.
                  </span>
                )}
              </label>

              <section className="bloque">
                <h2>2. Horario y acceso</h2>
                <p className="ayuda">
                  La fecha y la hora se interpretan según la zona horaria de este equipo.
                </p>
              </section>
              <div className="rejilla-campos rejilla-horario">
                <label className="campo">
                  <span>Fecha de inicio (obligatorio)</span>
                  <input
                    type="date"
                    min={hoyLocal()}
                    value={inicio.fecha}
                    onChange={(e) => setInicio((actual) => ({ ...actual, fecha: e.target.value }))}
                    required
                  />
                </label>

                <label className="campo">
                  <span>Hora de inicio (obligatorio)</span>
                  <input
                    type="time"
                    value={inicio.hora}
                    onChange={(e) => setInicio((actual) => ({ ...actual, hora: e.target.value }))}
                    required
                  />
                </label>

                <label className="campo">
                  <span>Duración (minutos, obligatorio)</span>
                  <input
                    type="number"
                    min={1}
                    max={DURACION_MAXIMA}
                    step={1}
                    value={duracion}
                    onChange={(e) => setDuracion(Number(e.target.value))}
                    required
                  />
                </label>

                <label className="campo">
                  <span>Tolerancia de ingreso (minutos)</span>
                  <input
                    type="number"
                    min={0}
                    max={Math.min(TOLERANCIA_MAXIMA, duracion || TOLERANCIA_MAXIMA)}
                    step={1}
                    value={tolerancia}
                    onChange={(e) => setTolerancia(Number(e.target.value))}
                  />
                </label>
              </div>

              <div className="campo">
                <label className="casilla">
                  <input
                    type="checkbox"
                    checked={guardarCodigo}
                    onChange={(e) => setGuardarCodigo(e.target.checked)}
                  />
                  <span>Mostrar el código de acceso solo al empezar</span>
                </label>
                <p className="ayuda">
                  Si marcas esta opción, el código no se mostrará antes de la hora de inicio,
                  tampoco en tu pantalla.
                </p>
              </div>

              <div className="campo">
                <label className="casilla">
                  <input
                    type="checkbox"
                    checked={mostrarRespuestasCorrectas}
                    onChange={(e) => setMostrarRespuestasCorrectas(e.target.checked)}
                  />
                  <span>Permitir revisar respuestas correctas después de entregar</span>
                </label>
                <p className="ayuda">
                  La clave solo estará disponible cuando el estudiante haya entregado el examen.
                </p>
              </div>

              <section className="bloque">
                <h2>3. Preguntas del examen</h2>
              </section>
              <div className="campo">
                <span>Bancos de preguntas (opcional)</span>
                {cargandoBancos ? (
                  <p className="tenue">Cargando bancos…</p>
                ) : errorBancos ? (
                  <div className="aviso" role="alert">
                    <p>No se pudo cargar la lista de bancos: {errorBancos}</p>
                    <button
                      type="button"
                      className="boton boton-secundario"
                      onClick={reintentarBancos}
                    >
                      Reintentar bancos
                    </button>
                    <p className="ayuda">
                      Si continúas sin un banco, podrás añadir preguntas después, pero primero
                      verifica que no estés dejando fuera uno que querías usar.
                    </p>
                  </div>
                ) : bancos.length === 0 ? (
                  <p className="ayuda">
                    Aún no tienes bancos. Puedes{' '}
                    <Link to={cursoId ? `/bancos?curso=${encodeURIComponent(cursoId)}` : '/bancos'}>
                      crear o importar un banco
                      {cursoSeleccionado ? ` para ${cursoSeleccionado.name}` : ''}
                    </Link>
                    , o continuar y escribir preguntas en el examen después.
                  </p>
                ) : (
                  <>
                    <p className="ayuda" style={{ marginBottom: 0 }}>
                      Los bancos de este curso y los generales aparecen primero. Puedes elegir otros
                      también. Si no marcas ninguno, podrás añadir preguntas directamente al examen.
                    </p>
                    <ul className="selector-bancos">
                      {bancosOrdenados.map((banco) => (
                        <li key={banco.id}>
                          <label>
                            <input
                              type="checkbox"
                              checked={elegidos.includes(banco.id)}
                              disabled={banco.question_count === 0}
                              onChange={() => alternar(banco.id)}
                            />
                            <span className="selector-banco-detalle">
                              <strong>
                                {banco.name}
                                {banco.question_count === 0 && ' · sin preguntas'}
                              </strong>
                              <span className="ayuda">
                                {banco.course_id
                                  ? `Curso: ${cursoPorId.get(banco.course_id)?.name ?? 'asociado'}`
                                  : 'Sin curso'}
                              </span>
                            </span>
                            <span className="cuenta">
                              {banco.question_count} pregunta{banco.question_count === 1 ? '' : 's'}
                            </span>
                          </label>
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </div>

              {elegidos.length > 0 && (
                <label className="campo" style={{ maxWidth: '280px' }}>
                  <span>Preguntas por estudiante</span>
                  <input
                    type="number"
                    min={1}
                    max={disponibles || undefined}
                    value={cuantas}
                    onChange={(e) => setCuantas(e.target.value)}
                    placeholder={`Todas (${disponibles})`}
                  />
                  <p className="ayuda">
                    De las {disponibles} disponibles. Cada estudiante recibe su propio sorteo, y
                    siempre el mismo aunque recargue la página.
                  </p>
                  {demasiadas && (
                    <p className="aviso">
                      Solo hay {disponibles} preguntas en los bancos marcados. Cada estudiante
                      recibirá esas {disponibles}.
                    </p>
                  )}
                </label>
              )}

              <section className="bloque">
                <h2>4. Supervisión e indicaciones</h2>
              </section>
              <label className="campo">
                <span>Nivel de supervisión</span>
                <select
                  value={preset}
                  onChange={(e) => {
                    const nuevo = e.target.value as SupervisionPreset
                    if (nuevo === 'custom' && preset !== 'custom') {
                      setModulos(new Set(MODULOS_DE_PRESET[preset]))
                    }
                    setPreset(nuevo)
                  }}
                >
                  {PRESETS.map((p) => (
                    <option key={p.valor} value={p.valor}>
                      {p.nombre}
                    </option>
                  ))}
                </select>
                {elegido && <span className="ayuda">{elegido.detalle}</span>}
              </label>

              {preset === 'custom' && <SelectorModulos elegidos={modulos} onChange={setModulos} />}

              <label className="campo">
                <span>Indicaciones para el estudiante (opcional)</span>
                <textarea
                  rows={3}
                  value={descripcion}
                  onChange={(e) => setDescripcion(e.target.value)}
                  maxLength={2000}
                />
              </label>

              {elegidos.length === 0 && (
                <p className="aviso aviso-neutro" role="status">
                  Aún no elegiste preguntas. Al continuar se creará el examen y se abrirá el editor;
                  añade preguntas antes de compartir el código.
                </p>
              )}

              <div className="fila">
                <button type="submit" className="boton" disabled={enviando}>
                  {enviando
                    ? 'Creando…'
                    : elegidos.length === 0
                      ? 'Crear examen y añadir preguntas'
                      : 'Crear examen'}
                </button>
                <button
                  type="button"
                  className="boton boton-secundario"
                  onClick={() => (comoPanel ? onCerrar?.() : navegar('/sesiones'))}
                >
                  Cancelar
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </>
  )
}

/** Mañana a las 08:00 en la zona horaria local. */
function inicioPorDefecto(): { fecha: string; hora: string } {
  const manana = new Date()
  manana.setDate(manana.getDate() + 1)
  manana.setHours(8, 0, 0, 0)
  const pad = (n: number): string => String(n).padStart(2, '0')
  return {
    fecha: `${manana.getFullYear()}-${pad(manana.getMonth() + 1)}-${pad(manana.getDate())}`,
    hora: `${pad(manana.getHours())}:${pad(manana.getMinutes())}`
  }
}
