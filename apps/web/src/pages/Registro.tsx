import { useRef, useState, type FormEvent } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { Burbuja } from '../components/Burbuja'
import { CapaPublica } from '../components/Capas'
import { ApiError, api } from '../lib/api'
import { useAuth } from '../lib/auth-context'
import { FOTOS } from '../lib/fotos-portada'
import {
  ORDEN,
  revisarRegistro,
  type CampoRegistro,
  type ErroresRegistro,
  type Rol
} from '../lib/registro'
import { inicioSegunRol } from '../lib/rutas'
import { authEnabled } from '../lib/supabase'
import { useBurbuja } from '../lib/use-burbuja'
import { Tecleado } from './Login'

/**
 * Crear cuenta, como docente o como estudiante.
 *
 * Misma casa que el acceso: título tecleado a la izquierda, formulario en su
 * panel a la derecha. Cada campo se revisa aquí con las reglas de la API
 * (`lib/registro.ts`) y el error va junto al campo; al terminar se inicia
 * sesión sola y se llega al panel que corresponde al rol.
 */
export function Registro() {
  const { entrar, token, cargando, rol: rolActual } = useAuth()
  const [nombre, setNombre] = useState('')
  const [correo, setCorreo] = useState('')
  const [clave, setClave] = useState('')
  const [confirmacion, setConfirmacion] = useState('')
  const [rol, setRol] = useState<Rol>('student')
  const [codigo, setCodigo] = useState('')
  const [verClave, setVerClave] = useState(false)
  const [errores, setErrores] = useState<ErroresRegistro>({})
  const [error, setError] = useState<string>()
  const [enviando, setEnviando] = useState(false)
  /** Solo sin cuentas (modo desarrollo): la cuenta se creó pero no hay con qué iniciar sesión. */
  const [creada, setCreada] = useState(false)
  const raiz = useRef<HTMLDivElement>(null)
  const lienzo = useRef<HTMLCanvasElement>(null)
  const campos = useRef<Partial<Record<CampoRegistro, HTMLInputElement | null>>>({})

  useBurbuja(raiz, lienzo)

  // Sin Supabase (modo desarrollo y pruebas de caja negra) el formulario se muestra igual: crea la
  // cuenta en la API y avisa, porque no hay inicio de sesión al que pasar.
  if (!cargando && token && rolActual) return <Navigate to={inicioSegunRol(rolActual)} replace />

  function limpiar(campo: CampoRegistro): void {
    setErrores((antes) => ({ ...antes, [campo]: undefined }))
  }

  async function enviar(evento: FormEvent): Promise<void> {
    evento.preventDefault()
    setError(undefined)
    const encontrados = revisarRegistro({ nombre, correo, clave, confirmacion, rol, codigo })
    setErrores(encontrados)
    const primero = ORDEN.find((c) => encontrados[c])
    if (primero) return campos.current[primero]?.focus()

    setEnviando(true)
    try {
      await api.registerAccount({
        email: correo.trim(),
        password: clave,
        full_name: nombre.trim(),
        role: rol,
        student_code: rol === 'student' && codigo.trim() ? codigo.replace(/\s/g, '') : null
      })
      // Con la cuenta creada se entra directamente; al llegar el perfil este
      // componente redirige al panel del rol.
      if (authEnabled) await entrar(correo.trim(), clave)
      else setCreada(true)
    } catch (fallo) {
      if (fallo instanceof ApiError && fallo.status === 409) {
        setErrores({ correo: fallo.message })
        campos.current.correo?.focus()
      } else {
        setError(fallo instanceof Error ? fallo.message : 'No se pudo crear la cuenta')
      }
    } finally {
      setEnviando(false)
    }
  }

  function campo(
    id: CampoRegistro,
    etiqueta: string,
    props: React.InputHTMLAttributes<HTMLInputElement>,
    nota?: string
  ) {
    const idError = `registro-${id}-error`
    const idNota = `registro-${id}-nota`
    const describe = [errores[id] && idError, nota && idNota].filter(Boolean).join(' ') || undefined
    return (
      <div className="pub-campo">
        <label htmlFor={`registro-${id}`}>{etiqueta}</label>
        <input
          ref={(el) => {
            campos.current[id] = el
          }}
          id={`registro-${id}`}
          aria-invalid={errores[id] ? true : undefined}
          aria-describedby={describe}
          {...props}
        />
        {nota && !errores[id] && (
          <p id={idNota} className="pub-campo-ayuda">
            {nota}
          </p>
        )}
        {errores[id] && (
          <p id={idError} className="pub-campo-error">
            {errores[id]}
          </p>
        )}
      </div>
    )
  }

  return (
    <CapaPublica enAcceso>
      <div ref={raiz} className="pub-acceso pub-marco">
        <canvas ref={lienzo} className="pub-lienzo" aria-hidden="true" />

        <div className="pub-acceso-portada">
          <Tecleado texto="Únete" />
          <p className="pub-intro" data-burbuja-refracta>
            Crea tu cuenta de docente o de estudiante en un minuto.
          </p>
          <Burbuja fotos={[FOTOS.escribe]} ancla sigue />
        </div>

        <section
          className="pub-acceso-panel"
          aria-labelledby="registro-titulo"
          data-burbuja-evita="lado"
        >
          <h2 id="registro-titulo">Crear cuenta</h2>

          <form className="pub-formulario" onSubmit={(e) => void enviar(e)} noValidate>
            {error && (
              <p className="pub-error" role="alert">
                {error}
              </p>
            )}
            {creada && (
              <p className="pub-campo-ayuda" role="status">
                Cuenta creada. En este modo de desarrollo no hay inicio de sesión.
              </p>
            )}

            <fieldset className="pub-roles">
              <legend>Me registro como</legend>
              {(
                [
                  ['student', 'Estudiante', 'Rindo exámenes supervisados.'],
                  ['teacher', 'Docente', 'Creo exámenes y reviso los casos.']
                ] as const
              ).map(([valor, titulo, detalle]) => (
                <label key={valor} className="pub-rol" data-elegido={rol === valor || undefined}>
                  <input
                    type="radio"
                    name="rol"
                    value={valor}
                    checked={rol === valor}
                    onChange={() => {
                      setRol(valor)
                      limpiar('codigo')
                    }}
                  />
                  <span className="pub-rol-titulo">{titulo}</span>
                  <span className="pub-rol-detalle">{detalle}</span>
                </label>
              ))}
            </fieldset>

            {campo('nombre', 'Nombre completo', {
              type: 'text',
              autoComplete: 'name',
              value: nombre,
              maxLength: 120,
              placeholder: 'Ana Torres Ruiz',
              onChange: (e) => {
                setNombre(e.target.value)
                limpiar('nombre')
              }
            })}

            {campo('correo', 'Correo', {
              type: 'email',
              inputMode: 'email',
              autoComplete: 'email',
              autoCapitalize: 'none',
              spellCheck: false,
              maxLength: 254,
              value: correo,
              placeholder: 'nombre@upao.edu.pe',
              onChange: (e) => {
                setCorreo(e.target.value)
                limpiar('correo')
              }
            })}

            {rol === 'student' &&
              campo(
                'codigo',
                'Código de estudiante (opcional)',
                {
                  type: 'text',
                  inputMode: 'numeric',
                  autoComplete: 'off',
                  maxLength: 14,
                  value: codigo,
                  placeholder: '000123456',
                  onChange: (e) => {
                    // Solo dígitos y espacios: lo demás no entra ni al teclear.
                    setCodigo(e.target.value.replace(/[^\d\s]/g, ''))
                    limpiar('codigo')
                  }
                },
                'El que figura en tu carné universitario.'
              )}

            <div className="pub-campo">
              <label htmlFor="registro-clave">Contraseña</label>
              <div className="pub-campo-clave">
                <input
                  ref={(el) => {
                    campos.current.clave = el
                  }}
                  id="registro-clave"
                  type={verClave ? 'text' : 'password'}
                  autoComplete="new-password"
                  maxLength={72}
                  value={clave}
                  onChange={(e) => {
                    setClave(e.target.value)
                    limpiar('clave')
                  }}
                  aria-invalid={errores.clave ? true : undefined}
                  aria-describedby={errores.clave ? 'registro-clave-error' : 'registro-clave-nota'}
                />
                <button
                  type="button"
                  className="pub-campo-ver"
                  aria-controls="registro-clave"
                  aria-pressed={verClave}
                  onClick={() => setVerClave((antes) => !antes)}
                >
                  {verClave ? 'Ocultar' : 'Mostrar'}
                </button>
              </div>
              {errores.clave ? (
                <p id="registro-clave-error" className="pub-campo-error">
                  {errores.clave}
                </p>
              ) : (
                <p id="registro-clave-nota" className="pub-campo-ayuda">
                  Al menos 8 caracteres, con una letra y un número.
                </p>
              )}
            </div>

            {campo('confirmacion', 'Repite la contraseña', {
              type: verClave ? 'text' : 'password',
              autoComplete: 'new-password',
              maxLength: 72,
              value: confirmacion,
              onChange: (e) => {
                setConfirmacion(e.target.value)
                limpiar('confirmacion')
              }
            })}

            <button type="submit" className="pub-boton pub-acceso-entrar" disabled={enviando}>
              {enviando ? 'Creando cuenta…' : 'Crear cuenta'}
            </button>
          </form>

          <p className="pub-acceso-ayuda">
            ¿Ya tienes cuenta? <Link to="/login">Inicia sesión</Link>.
          </p>
        </section>
      </div>
    </CapaPublica>
  )
}
