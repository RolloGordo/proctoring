import { useEffect, useState, type FormEvent } from 'react'
import { api, type Question, type StudentAnswer, type SubmissionAnswers } from '../lib/api'
import { puntos } from '../lib/formato'
import { nombreDeTipo } from '../lib/preguntas'

/**
 * Las respuestas de un estudiante y la calificación de sus desarrollos
 * (hallazgo AD-01). Antes la revisión no mostraba ninguna respuesta y un
 * desarrollo no tenía forma de calificarse: la nota quedaba parcial para siempre.
 *
 * La nota la recalcula la API con la misma regla que al entregar; aquí solo se
 * muestra lo que devuelve.
 */
export function RespuestasEstudiante({
  sessionId,
  studentId,
  token,
  onNota
}: {
  sessionId: string
  studentId: string
  token?: string
  onNota: (datos: SubmissionAnswers) => void
}) {
  const [datos, setDatos] = useState<SubmissionAnswers>()
  const [error, setError] = useState<string>()

  useEffect(() => {
    let cancelado = false
    api
      .submissionAnswers(sessionId, studentId, token)
      .then((respuesta) => {
        if (cancelado) return
        setDatos(respuesta)
        onNota(respuesta)
      })
      .catch((fallo: Error) => !cancelado && setError(fallo.message))
    return () => {
      cancelado = true
    }
  }, [sessionId, studentId, token, onNota])

  function calificado(nuevos: SubmissionAnswers): void {
    setDatos(nuevos)
    onNota(nuevos)
  }

  if (error) return <p className="aviso">No se pudieron cargar las respuestas: {error}</p>
  if (!datos) return <p className="tenue">Cargando respuestas…</p>
  if (datos.items.length === 0) return <p className="tenue">Este examen no tiene preguntas.</p>

  const entregado = datos.submitted_at !== null
  return (
    <ol className="respuestas-estudiante">
      {datos.items.map(({ question, answer }, indice) => (
        <li key={question.id} className="respuesta-item">
          <div className="respuesta-cabecera">
            <strong>
              {indice + 1}. {question.statement}
            </strong>
            <span className="tenue">
              {nombreDeTipo(question.question_type)} · {puntos(question.points)}
            </span>
          </div>
          <RespuestaDada question={question} answer={answer} />
          {question.question_type === 'essay' ? (
            answer && entregado ? (
              <CalificarDesarrollo
                sessionId={sessionId}
                studentId={studentId}
                question={question}
                answer={answer}
                token={token}
                onCalificado={calificado}
              />
            ) : (
              <p className="ayuda">
                {answer ? 'Se califica cuando el estudiante entregue.' : 'En blanco: vale 0.'}
              </p>
            )
          ) : (
            <Correccion answer={answer} question={question} />
          )}
        </li>
      ))}
    </ol>
  )
}

function RespuestaDada({ question, answer }: { question: Question; answer: StudentAnswer | null }) {
  if (!answer) return <p className="tenue">Sin responder.</p>
  const elegidas = new Set([
    ...(answer.selected_option_id ? [answer.selected_option_id] : []),
    ...answer.selected_option_ids
  ])
  if (question.options.length > 0) {
    return (
      <ul className="respuesta-opciones">
        {question.options.map((opcion) => (
          <li key={opcion.id}>
            {elegidas.has(opcion.id) ? '● ' : '○ '}
            {opcion.option_text}
            {opcion.is_correct && <span className="tenue"> (correcta)</span>}
          </li>
        ))}
      </ul>
    )
  }
  if (question.question_type === 'numeric') {
    return (
      <p>
        Respondió <strong>{answer.numeric_answer ?? '—'}</strong>
        {question.correct_numeric_answer !== null && (
          <span className="tenue"> · esperada {question.correct_numeric_answer}</span>
        )}
      </p>
    )
  }
  return (
    <blockquote className="respuesta-texto">
      {answer.text_answer?.trim() ? answer.text_answer : <span className="tenue">(vacío)</span>}
      {question.correct_text_answer && (
        <footer className="tenue">Esperada: {question.correct_text_answer}</footer>
      )}
    </blockquote>
  )
}

function Correccion({ question, answer }: { question: Question; answer: StudentAnswer | null }) {
  if (!answer || answer.is_correct === null) return null
  return (
    <p className={answer.is_correct ? 'texto-bien' : 'texto-mal'}>
      {answer.is_correct ? 'Correcta' : 'Incorrecta'} ·{' '}
      {puntos(answer.points_awarded ?? 0)} de {puntos(question.points)}
    </p>
  )
}

function CalificarDesarrollo({
  sessionId,
  studentId,
  question,
  answer,
  token,
  onCalificado
}: {
  sessionId: string
  studentId: string
  question: Question
  answer: StudentAnswer
  token?: string
  onCalificado: (datos: SubmissionAnswers) => void
}) {
  const [valor, setValor] = useState(answer.points_awarded ?? '')
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState<string>()
  const maximo = Number(question.points)
  const numero = Number(valor)
  const invalido = valor.trim() === '' || !Number.isFinite(numero) || numero < 0 || numero > maximo

  async function guardar(evento: FormEvent): Promise<void> {
    evento.preventDefault()
    if (invalido) {
      setError(`Pon un puntaje entre 0 y ${maximo}.`)
      return
    }
    setError(undefined)
    setGuardando(true)
    try {
      onCalificado(await api.gradeEssay(sessionId, studentId, question.id, String(numero), token))
    } catch (fallo) {
      setError(fallo instanceof Error ? fallo.message : 'No se pudo guardar la nota')
    } finally {
      setGuardando(false)
    }
  }

  const id = `nota-${question.id}`
  return (
    <form className="fila calificar-desarrollo" onSubmit={(e) => void guardar(e)} noValidate>
      <label htmlFor={id}>Puntos</label>
      <input
        id={id}
        type="number"
        inputMode="decimal"
        min={0}
        max={maximo}
        step="0.25"
        value={valor}
        aria-invalid={valor !== '' && invalido}
        onChange={(e) => setValor(e.target.value)}
        style={{ width: '6rem' }}
      />
      <span className="tenue">de {maximo}</span>
      <button type="submit" className="boton boton-secundario" disabled={guardando}>
        {guardando ? 'Guardando…' : answer.points_awarded === null ? 'Calificar' : 'Cambiar nota'}
      </button>
      {answer.points_awarded === null ? (
        <span className="severidad severidad-medium">Por calificar</span>
      ) : (
        <span className="severidad severidad-low">Calificado</span>
      )}
      {error && (
        <p className="aviso" role="alert">
          {error}
        </p>
      )}
    </form>
  )
}
