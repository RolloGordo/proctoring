import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { BancosDelExamen } from '../components/BancosDelExamen'
import { CamaraEnVivo } from '../components/CamaraEnVivo'
import {
  api,
  type Alert,
  type ExamSession,
  type Participant,
  type ProctoringEvent
} from '../lib/api'
import { useAuth } from '../lib/auth-context'
import { supabase } from '../lib/supabase'
import {
  cantidad,
  detalleEvento,
  duracion,
  fechaLarga,
  nombreEvento,
  nombrePreset,
  nombreSeveridad,
  soloHora
} from '../lib/formato'
import { CodigoAcceso } from '../components/CodigoAcceso'
import { mergeAlerts } from '../lib/live-alerts'
import { mergeEvents } from '../lib/live-events'
import { agrupar, modulosVigilados } from '../lib/modulos'
import { useListaAcotada } from '../lib/lista-acotada'
import { descargar, nombreSeguro, senalesACsv } from '../lib/exportar'
import { FiltroCorreo, SinCoincidencias, VerMas } from '../components/ControlesLista'

const CAMARAS_POR_PAGINA = 6

/**
 * Pantalla en vivo del docente.
 *
 * Las alertas llegan por **Supabase Realtime**: la API inserta una fila en
 * `alerts` y esta pantalla la recibe sin preguntar nada. Es lo que sostiene la
 * meta de avisar en menos de 5 s.
 *
 * Realtime solo trae lo que ocurre a partir de la suscripción, así que primero
 * se carga lo ya ocurrido por la API y después se escucha.
 */
export function SesionEnVivo({ enLienzo = false }: { enLienzo?: boolean } = {}) {
  const { id = '' } = useParams()
  const { token, userId } = useAuth()
  const location = useLocation()

  const [sesion, setSesion] = useState<ExamSession>()
  const [alertasSesion, setAlertasSesion] = useState<{
    sessionId: string
    datos: Alert[]
  }>()
  const [eventosSesion, setEventosSesion] = useState<{
    sessionId: string
    datos: ProctoringEvent[]
  }>()
  const [estadoParticipantes, setEstadoParticipantes] = useState<{
    sessionId: string
    datos: Participant[]
  }>()
  const [falloParticipantes, setFalloParticipantes] = useState<{
    sessionId: string
    mensaje: string
  }>()
  const [paginaCamaras, setPaginaCamaras] = useState({ sessionId: '', indice: 0 })
  const [enVivo, setEnVivo] = useState(false)
  const [error, setError] = useState<string>()
  const [actualizando, setActualizando] = useState(false)

  // Evita duplicados y conserva lo recibido por Realtime mientras termina la carga inicial.
  const vistas = useRef(new Map<string, Alert>())
  const versionCarga = useRef(0)

  const agregar = useCallback(
    (alerta: Alert) => {
      if (alerta.session_id !== id || vistas.current.has(alerta.id)) return
      vistas.current.set(alerta.id, alerta)
      setAlertasSesion((previo) => ({
        sessionId: id,
        datos: mergeAlerts(previo?.sessionId === id ? previo.datos : [], [alerta])
      }))
    },
    [id]
  )

  const cargarParticipantes = useCallback(() => {
    api
      .listParticipants(id, token)
      .then((datos) => {
        setEstadoParticipantes({ sessionId: id, datos })
        setFalloParticipantes(undefined)
      })
      .catch((fallo: Error) => setFalloParticipantes({ sessionId: id, mensaje: fallo.message }))
  }, [id, token])

  const cargarEventos = useCallback(() => {
    api
      .listEvents(id, token)
      .then((datos) =>
        setEventosSesion((previo) => ({
          sessionId: id,
          datos: mergeEvents(previo?.sessionId === id ? previo.datos : [], datos)
        }))
      )
      .catch((fallo: Error) => setError(fallo.message))
  }, [id, token])

  const cargarDatos = useCallback(() => {
    const version = ++versionCarga.current
    return Promise.all([
      api.getSession(id, token),
      api.listAlerts(id, token),
      api.listEvents(id, token)
    ])
      .then(([datosSesion, datosAlertas, datosEventos]) => {
        if (version !== versionCarga.current) return
        setError(undefined)
        setSesion(datosSesion)
        for (const alerta of datosAlertas) vistas.current.set(alerta.id, alerta)
        setAlertasSesion((previo) => ({
          sessionId: id,
          datos: mergeAlerts(
            datosAlertas,
            [...vistas.current.values()].filter((alerta) => alerta.session_id === id),
            previo?.sessionId === id ? previo.datos : []
          )
        }))
        setEventosSesion((previo) => ({
          sessionId: id,
          datos: mergeEvents(previo?.sessionId === id ? previo.datos : [], datosEventos)
        }))
      })
      .catch((fallo: unknown) => {
        if (version !== versionCarga.current) return
        setError(fallo instanceof Error ? fallo.message : 'No se pudieron actualizar los datos.')
      })
      .finally(() => {
        if (version === versionCarga.current) setActualizando(false)
      })
  }, [id, token])

  const eventos = useMemo(
    () => (eventosSesion?.sessionId === id ? eventosSesion.datos : []),
    [eventosSesion, id]
  )

  useEffect(() => {
    vistas.current.clear()
    void cargarDatos()
    return () => {
      versionCarga.current += 1
    }
  }, [id, cargarDatos])

  const actualizarDatos = useCallback(() => {
    setActualizando(true)
    void cargarDatos()
  }, [cargarDatos])

  useEffect(() => {
    cargarParticipantes()
  }, [cargarParticipantes])

  useEffect(() => {
    if (!supabase || !id) return

    // Se fija en una constante local: TypeScript no puede saber que el modulo
    // sigue siendo no nulo dentro de la funcion de limpieza.
    const cliente = supabase
    const canal = cliente
      .channel(`alertas-${id}`)
      .on(
        'postgres_changes',
        { event: 'INSERT', schema: 'public', table: 'alerts', filter: `session_id=eq.${id}` },
        (mensaje) => agregar(mensaje.new as Alert)
      )
      .on(
        'postgres_changes',
        {
          event: '*',
          schema: 'public',
          table: 'session_participants',
          filter: `session_id=eq.${id}`
        },
        cargarParticipantes
      )
      .on(
        'postgres_changes',
        {
          event: 'INSERT',
          schema: 'public',
          table: 'events',
          filter: `session_id=eq.${id}`
        },
        cargarEventos
      )
      .subscribe((estado) => {
        setEnVivo(estado === 'SUBSCRIBED')
        if (estado === 'SUBSCRIBED') cargarEventos()
      })

    return () => {
      void cliente.removeChannel(canal)
      setEnVivo(false)
    }
  }, [id, agregar, cargarParticipantes, cargarEventos])

  const alertas = useMemo(
    () => (alertasSesion?.sessionId === id ? alertasSesion.datos : []),
    [alertasSesion, id]
  )
  const eventoPorId = useMemo(
    () => new Map(eventos.map((evento) => [evento.id, evento])),
    [eventos]
  )
  const resumen = useMemo(() => {
    const porSeveridad = { high: 0, medium: 0, low: 0 }
    for (const alerta of alertas) porSeveridad[alerta.severity] += 1
    const estudiantes = new Set(eventos.map((e) => e.student_id)).size
    return { ...porSeveridad, estudiantes, eventos: eventos.length }
  }, [alertas, eventos])

  const participantes = useMemo(
    () => (estadoParticipantes?.sessionId === id ? estadoParticipantes.datos : []),
    [estadoParticipantes, id]
  )
  const errorParticipantes =
    falloParticipantes?.sessionId === id ? falloParticipantes.mensaje : undefined
  const participantesCargados =
    estadoParticipantes?.sessionId === id || falloParticipantes?.sessionId === id
  const participantesActivos = useMemo(
    () =>
      participantes.filter(
        (participante) => participante.can_take_exam && !participante.submitted_at
      ),
    [participantes]
  )
  /**
   * Cómo llamar a cada estudiante en las alertas.
   *
   * Las alertas decían «Estudiante e989cb23» mientras la lista de participantes
   * de esta misma pantalla tenía el nombre a mano. Un docente que revisa un
   * caso tiene que saber de quién habla: con un identificador recortado hay que
   * ir a otra pestaña a traducirlo, y eso con treinta estudiantes no se hace.
   *
   * Si no hay nombre se usa el correo, y solo si tampoco lo hay el
   * identificador. Un perfil incompleto no puede dejar la alerta sin dueno.
   */
  const comoSeLlama = useMemo(() => {
    const porId = new Map<string, string>()
    for (const participante of participantes) {
      const nombre = participante.student_name?.trim() || participante.student_email?.trim()
      if (nombre) porId.set(participante.student_id, nombre)
    }
    return porId
  }, [participantes])
  /** Correo y nombre de cada estudiante, para filtrar las listas. */
  const buscableDe = useMemo(() => {
    const porId = new Map<string, string>()
    for (const participante of participantes) {
      porId.set(
        participante.student_id,
        `${participante.student_email ?? ''} ${participante.student_name ?? ''}`
      )
    }
    return porId
  }, [participantes])
  // Las listas vienen de la más nueva a la más vieja: se ven las 6 últimas.
  const listaAlertas = useListaAcotada(alertas, (alerta) => buscableDe.get(alerta.student_id))
  const listaEventos = useListaAcotada(eventos, (evento) => buscableDe.get(evento.student_id))
  /** Todas las señales del examen a un CSV para Excel (no solo las visibles). */
  const exportarSenales = () => {
    const porId = new Map(participantes.map((p) => [p.student_id, p]))
    descargar(
      nombreSeguro('senales', sesion?.title ?? 'examen'),
      senalesACsv(eventos, (studentId) => ({
        nombre: porId.get(studentId)?.student_name,
        correo: porId.get(studentId)?.student_email
      }))
    )
  }

  const sinSenales = participantesActivos.filter((p) => p.supervision_lost_at).length
  const totalPaginasCamaras = Math.ceil(participantesActivos.length / CAMARAS_POR_PAGINA)
  const indicePagina = paginaCamaras.sessionId === id ? paginaCamaras.indice : 0
  const paginaVisible = Math.min(indicePagina, Math.max(0, totalPaginasCamaras - 1))
  const camarasVisibles = participantesActivos.slice(
    paginaVisible * CAMARAS_POR_PAGINA,
    (paginaVisible + 1) * CAMARAS_POR_PAGINA
  )

  if (error && !sesion) {
    return (
      <div>
        <p className="aviso" role="alert">
          {error}
        </p>
        <button type="button" className="boton boton-secundario" onClick={actualizarDatos}>
          Reintentar carga
        </button>
      </div>
    )
  }
  if (!sesion) return <p className="tenue">Cargando examen…</p>

  const avisoNavegacion = obtenerAvisoDeRuta(location.state)

  return (
    <>
      {avisoNavegacion && (
        <p className="aviso aviso-neutro" role="status">
          {avisoNavegacion}
        </p>
      )}
      {error && (
        <p className="aviso" role="alert">
          {error}
        </p>
      )}
      {enLienzo ? (
        <div className="fila actividad-acciones" style={{ justifyContent: 'space-between' }}>
          {/* HU-031: en el editor también se ve qué vigila este examen. */}
          <QueSeVigila sesion={sesion} />
          <div className="fila">
            <button
              type="button"
              className="boton boton-secundario"
              disabled={eventos.length === 0}
              onClick={exportarSenales}
            >
              Exportar a Excel
            </button>
            <button
              type="button"
              className="boton boton-secundario"
              onClick={actualizarDatos}
              disabled={actualizando}
            >
              {actualizando ? 'Actualizando…' : 'Actualizar actividad'}
            </button>
          </div>
        </div>
      ) : (
        <div className="encabezado-pagina">
          <div>
            <h1>{sesion.title}</h1>
            <p className="subtitulo">
              {fechaLarga(sesion.starts_at)} · {sesion.duration_minutes} min · supervisión{' '}
              {nombrePreset(sesion.preset).toLowerCase()}
            </p>
            <QueSeVigila sesion={sesion} />
          </div>
          <div className="acciones-sesion">
            <button
              type="button"
              className="boton boton-secundario"
              onClick={actualizarDatos}
              disabled={actualizando}
            >
              {actualizando ? 'Actualizando…' : 'Actualizar alertas y señales'}
            </button>
            <button
              type="button"
              className="boton boton-secundario"
              disabled={eventos.length === 0}
              onClick={exportarSenales}
            >
              Exportar a Excel
            </button>
            <div style={{ textAlign: 'right' }}>
              <CodigoAcceso codigo={sesion.access_code} />
            </div>
            <div className="fila">
              <Link to={`/sesiones/${id}/preguntas`} className="boton boton-secundario">
                Preguntas
              </Link>
              <Link to={`/sesiones/${id}/editar`} className="boton boton-secundario">
                Contenido
              </Link>
              <Link to={`/sesiones/${id}/participantes`} className="boton boton-secundario">
                Participantes
              </Link>
              <Link to={`/sesiones/${id}/resultados`} className="boton boton-secundario">
                Resultados
              </Link>
            </div>
          </div>
        </div>
      )}

      <div className="panel-resumen">
        <Dato valor={resumen.high} etiqueta="Alertas altas" tono="high" />
        <Dato valor={resumen.medium} etiqueta="Alertas medias" tono="medium" />
        <Dato valor={resumen.eventos} etiqueta="Señales registradas" />
        <Dato valor={resumen.estudiantes} etiqueta="Estudiantes con actividad" />
      </div>

      {!enLienzo && <BancosDelExamen sessionId={id} />}

      {/* HU-038: en el editor también, sin tener que abrir las cámaras una por una. */}
      {'live_monitoring' in sesion.modules && (
        <section className="bloque">
          <div className="encabezado-seccion">
            <h2>Cámaras en vivo</h2>
            <span className="tenue">{cantidad(participantesActivos.length, 'estudiante rindiendo', 'estudiantes rindiendo')}</span>
            {sinSenales > 0 && (
              // AT-19/AT-20: la app de escritorio de estos estudiantes dejó de latir.
              <span className="severidad severidad-high" role="status">
                {cantidad(sinSenales, 'estudiante sin señales de la app', 'estudiantes sin señales de la app')}
              </span>
            )}
          </div>
          <div className="tarjeta">
            <div className="tarjeta-cuerpo">
              <p className="ayuda">
                No se está grabando. Las imágenes se transmiten solo mientras las miras y no se
                guardan. El estudiante ve en su pantalla cuando su cámara está siendo observada.
              </p>
              {errorParticipantes && <p className="aviso">{errorParticipantes}</p>}
              {!participantesCargados ? (
                <p className="tenue">Cargando participantes…</p>
              ) : participantesActivos.length === 0 ? (
                <p className="tenue">No hay estudiantes rindiendo en este momento.</p>
              ) : !userId ? (
                <p className="aviso">No se pudo identificar al docente para abrir las cámaras.</p>
              ) : (
                <>
                  <div className="cuadricula-camaras">
                    {camarasVisibles.map((participante) => (
                      <CamaraEnVivo
                        key={participante.student_id}
                        sessionId={id}
                        studentId={participante.student_id}
                        teacherId={userId}
                        nombre={
                          participante.student_name ?? participante.student_email ?? undefined
                        }
                      />
                    ))}
                  </div>
                  {totalPaginasCamaras > 1 && (
                    <nav className="paginacion-camaras" aria-label="Páginas de cámaras">
                      <button
                        type="button"
                        className="boton boton-secundario"
                        onClick={() =>
                          setPaginaCamaras({
                            sessionId: id,
                            indice: Math.max(0, paginaVisible - 1)
                          })
                        }
                        disabled={paginaVisible === 0}
                      >
                        Anterior
                      </button>
                      <span className="tenue">
                        Página {paginaVisible + 1} de {totalPaginasCamaras}
                      </span>
                      <button
                        type="button"
                        className="boton boton-secundario"
                        onClick={() =>
                          setPaginaCamaras({
                            sessionId: id,
                            indice: Math.min(totalPaginasCamaras - 1, paginaVisible + 1)
                          })
                        }
                        disabled={paginaVisible >= totalPaginasCamaras - 1}
                      >
                        Siguiente
                      </button>
                    </nav>
                  )}
                </>
              )}
            </div>
          </div>
        </section>
      )}

      {!supabase && (
        <p className="aviso aviso-neutro">
          Supabase no está configurado, así que no hay alertas en vivo. Esta pantalla muestra lo que
          ya está registrado. Rellena <code>VITE_SUPABASE_URL</code> y{' '}
          <code>VITE_SUPABASE_PUBLISHABLE_KEY</code> para activarlas.
        </p>
      )}

      <div className="columnas">
        <section>
          <div className="encabezado-seccion">
            <h2>Alertas</h2>
            {supabase && (
              <span className="en-vivo">
                <span className={enVivo ? 'punto punto-activo' : 'punto'} />
                {enVivo ? 'En vivo' : 'Sin conexión'}
              </span>
            )}
          </div>

          <div className="tarjeta">
            {alertas.length === 0 ? (
              <div className="vacio">
                <h3>Sin alertas</h3>
                <p className="subtitulo">
                  Las señales leves se registran pero no interrumpen. Aquí solo aparece lo que
                  merece tu atención.
                </p>
              </div>
            ) : (
              <>
                <div className="controles-lista">
                  <FiltroCorreo valor={listaAlertas.filtro} onCambio={listaAlertas.setFiltro} />
                  <span className="ayuda">
                    {listaAlertas.visibles.length} de {listaAlertas.coincidencias}
                  </span>
                </div>
                {listaAlertas.visibles.length === 0 && (
                  <SinCoincidencias filtro={listaAlertas.filtro} />
                )}
                <ul className="lista-alertas">
                  {listaAlertas.visibles.map((alerta) => (
                    <li key={alerta.id}>
                      <span className={`severidad severidad-${alerta.severity}`}>
                        {nombreSeveridad(alerta.severity)}
                      </span>
                      <div>
                        <p className="motivo">{alerta.reason}</p>
                        <p className="ayuda">
                          <Link to={`/sesiones/${id}/estudiantes/${alerta.student_id}`}>
                            {comoSeLlama.get(alerta.student_id) ??
                              `Estudiante ${alerta.student_id.slice(0, 8)}`}
                          </Link>
                        </p>
                        {eventoPorId.get(alerta.event_id) && (
                          <p className="ayuda">
                            {detalleEvento(eventoPorId.get(alerta.event_id)!.metadata)}
                          </p>
                        )}
                      </div>
                      <span className="hora">{soloHora(alerta.created_at)}</span>
                    </li>
                  ))}
                </ul>
                <VerMas restantes={listaAlertas.restantes} onClick={listaAlertas.verMas} />
              </>
            )}
          </div>
        </section>

        <section>
          <div className="encabezado-seccion">
            <h2>Todas las señales</h2>
          </div>

          <div className="tarjeta">
            {eventos.length === 0 ? (
              <div className="vacio">
                <h3>Todavía no hay actividad</h3>
                <p className="subtitulo">Aparecerá en cuanto un estudiante empiece el examen.</p>
              </div>
            ) : (
              <>
                <div className="controles-lista">
                  <FiltroCorreo valor={listaEventos.filtro} onCambio={listaEventos.setFiltro} />
                  <span className="ayuda">
                    {listaEventos.visibles.length} de {listaEventos.coincidencias}
                  </span>
                </div>
                {listaEventos.visibles.length === 0 && (
                  <SinCoincidencias filtro={listaEventos.filtro} />
                )}
                <table className="tabla">
                  <thead>
                    <tr>
                      <th>Señal</th>
                      <th>Detalle</th>
                      <th>Duración</th>
                      <th>Nivel</th>
                      <th>Hora</th>
                    </tr>
                  </thead>
                  <tbody>
                    {listaEventos.visibles.map((evento) => (
                      <tr key={evento.id}>
                        <td>
                          {nombreEvento(evento.event_type)}
                          <p className="ayuda">
                            <Link to={`/sesiones/${id}/estudiantes/${evento.student_id}`}>
                              {comoSeLlama.get(evento.student_id) ??
                                `Estudiante ${evento.student_id.slice(0, 8)}`}
                            </Link>
                          </p>
                        </td>
                        <td className="tenue">{detalleEvento(evento.metadata) || '—'}</td>
                        <td className="tenue">
                          {evento.duration_ms > 0 ? duracion(evento.duration_ms) : '—'}
                        </td>
                        <td>
                          <span className={`severidad severidad-${evento.severity}`}>
                            {nombreSeveridad(evento.severity)}
                          </span>
                        </td>
                        <td className="hora">{soloHora(evento.started_at)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <VerMas restantes={listaEventos.restantes} onClick={listaEventos.verMas} />
              </>
            )}
          </div>
        </section>
      </div>
    </>
  )
}

function obtenerAvisoDeRuta(estado: unknown): string | undefined {
  if (typeof estado !== 'object' || estado === null || !('aviso' in estado)) return
  return typeof estado.aviso === 'string' ? estado.aviso : undefined
}

function Dato({
  valor,
  etiqueta,
  tono
}: {
  valor: number
  etiqueta: string
  tono?: 'high' | 'medium'
}) {
  return (
    <div className="tarjeta dato">
      <p className={tono ? `cifra cifra-${tono}` : 'cifra'}>{valor}</p>
      <p className="etiqueta">{etiqueta}</p>
    </div>
  )
}

/**
 * Lo mismo que lee el estudiante en la sala de espera, contado al docente.
 *
 * Plegado: se consulta al preparar el examen y estorba mientras se vigila. Pero
 * tiene que estar, sobre todo en un examen personalizado, donde el nombre del
 * nivel no dice nada de lo que se eligió.
 */
function QueSeVigila({ sesion }: { sesion: ExamSession }) {
  const grupos = agrupar(modulosVigilados(sesion))
  if (grupos.length === 0) return null
  const total = grupos.reduce((suma, g) => suma + g.modulos.length, 0)

  return (
    <details className="sesion-vigila">
      <summary>Qué se vigila ({total})</summary>
      <dl>
        {grupos.map(({ grupo, modulos }) => (
          <div key={grupo.id}>
            <dt>{grupo.docente}</dt>
            <dd>{modulos.map((m) => m.nombre).join(' · ')}</dd>
          </div>
        ))}
      </dl>
    </details>
  )
}
