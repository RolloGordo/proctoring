"""Calificación automática: qué cuenta como acierto y qué se deja al docente."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from proctoring_api.domain.answer import Answer
from proctoring_api.domain.grading import (
    InvalidGradeError,
    grade_answer,
    manual_grade,
    normalize_text,
    score_exam,
)
from proctoring_api.domain.question import Question, QuestionType

NOW = datetime(2026, 10, 5, 15, 0, tzinfo=UTC)
PARTICIPANTE = uuid4()


def pregunta(tipo: QuestionType, puntos: int = 2, **extra: object) -> Question:
    return Question.create(
        session_id=uuid4(),
        position=1,
        question_type=tipo,
        statement="Enunciado",
        points=Decimal(puntos),
        **extra,  # type: ignore[arg-type]
    )


def respuesta(q: Question, **campos: object) -> Answer:
    return Answer(
        id=uuid4(),
        participant_id=PARTICIPANTE,
        question_id=q.id,
        answered_at=NOW,
        **campos,  # type: ignore[arg-type]
    )


def opcion_multiple() -> Question:
    return pregunta(
        QuestionType.MULTIPLE_CHOICE,
        options=[("Correcta", True), ("Incorrecta", False), ("Otra", False)],
    )


class TestOpciones:
    def test_acierta_si_elige_la_correcta(self) -> None:
        q = opcion_multiple()

        resultado = grade_answer(q, respuesta(q, selected_option_id=q.options[0].id))

        assert resultado.is_correct is True
        assert resultado.points == Decimal(2)

    def test_falla_si_elige_otra_y_gana_cero(self) -> None:
        q = opcion_multiple()

        resultado = grade_answer(q, respuesta(q, selected_option_id=q.options[1].id))

        assert resultado.is_correct is False
        assert resultado.points == Decimal(0)

    def test_verdadero_o_falso(self) -> None:
        q = pregunta(QuestionType.TRUE_FALSE, options=[("Verdadero", False), ("Falso", True)])

        assert grade_answer(q, respuesta(q, selected_option_id=q.options[1].id)).is_correct is True
        assert grade_answer(q, respuesta(q, selected_option_id=q.options[0].id)).is_correct is False

    def test_con_varias_correctas_vale_cualquiera_de_ellas(self) -> None:
        # El dominio admite varias (hara falta al importar QTI); una respuesta
        # guardada apunta a una sola opcion.
        q = pregunta(
            QuestionType.MULTIPLE_CHOICE,
            options=[("A", True), ("B", True), ("C", False)],
        )

        assert grade_answer(q, respuesta(q, selected_option_id=q.options[1].id)).is_correct is True


class TestVariasCorrectas:
    """`MULTIPLE_SELECT`: se marcan todas las que correspondan.

    La regla es **todo o nada**. Nota parcial seria mas amable, pero tambien
    premia marcarlo todo, y entonces la pregunta deja de medir si alguien sabe
    cuales son. Como es la regla con la que se califica a una persona, se prueba
    entera en vez de confiar en que se entienda.
    """

    def tres(self) -> Question:
        return pregunta(
            QuestionType.MULTIPLE_SELECT,
            options=[("A", True), ("B", True), ("C", False)],
        )

    def test_marcar_exactamente_las_correctas_acierta(self) -> None:
        q = self.tres()

        marcada = respuesta(q, selected_option_ids=(q.options[0].id, q.options[1].id))

        assert grade_answer(q, marcada).is_correct is True
        assert grade_answer(q, marcada).points == q.points

    def test_el_orden_en_que_se_marcaron_da_igual(self) -> None:
        q = self.tres()

        al_reves = respuesta(q, selected_option_ids=(q.options[1].id, q.options[0].id))

        assert grade_answer(q, al_reves).is_correct is True

    def test_quedarse_corto_falla(self) -> None:
        # Media respuesta no es media nota: o sabe cuales son o no.
        q = self.tres()

        assert (
            grade_answer(q, respuesta(q, selected_option_ids=(q.options[0].id,))).is_correct
            is False
        )

    def test_marcarlo_todo_falla(self) -> None:
        # Lo que hace que la regla sirva: si marcarlo todo acertara, la pregunta
        # no mediria nada. Cubre tambien el caso de marcar las correctas **y**
        # ademas una incorrecta, que con estas opciones es lo mismo.
        q = self.tres()

        todas = respuesta(q, selected_option_ids=tuple(o.id for o in q.options))

        assert grade_answer(q, todas).is_correct is False

        con_sobra = respuesta(
            q, selected_option_ids=(q.options[0].id, q.options[1].id, q.options[2].id)
        )

        assert grade_answer(q, con_sobra).is_correct is False

    def test_no_marcar_nada_falla_pero_no_revienta(self) -> None:
        q = self.tres()

        assert grade_answer(q, respuesta(q, selected_option_ids=())).is_correct is False

    def test_sin_responder_falla(self) -> None:
        assert grade_answer(self.tres(), None).is_correct is False


class TestNumericas:
    def test_acierta_con_el_valor_exacto(self) -> None:
        q = pregunta(QuestionType.NUMERIC, correct_numeric_answer=Decimal("10"))

        assert grade_answer(q, respuesta(q, numeric_answer=Decimal("10"))).is_correct is True

    def test_diez_y_diez_punto_cero_son_lo_mismo(self) -> None:
        q = pregunta(QuestionType.NUMERIC, correct_numeric_answer=Decimal("10"))

        assert grade_answer(q, respuesta(q, numeric_answer=Decimal("10.0"))).is_correct is True

    def test_sin_tolerancia_un_valor_cercano_no_vale(self) -> None:
        q = pregunta(QuestionType.NUMERIC, correct_numeric_answer=Decimal("10"))

        assert grade_answer(q, respuesta(q, numeric_answer=Decimal("10.01"))).is_correct is False

    def test_con_tolerancia_vale_dentro_del_margen_en_ambos_sentidos(self) -> None:
        q = pregunta(
            QuestionType.NUMERIC,
            correct_numeric_answer=Decimal("10"),
            numeric_tolerance=Decimal("0.5"),
        )

        assert grade_answer(q, respuesta(q, numeric_answer=Decimal("10.5"))).is_correct is True
        assert grade_answer(q, respuesta(q, numeric_answer=Decimal("9.5"))).is_correct is True
        assert grade_answer(q, respuesta(q, numeric_answer=Decimal("10.51"))).is_correct is False


class TestCompletar:
    @pytest.mark.parametrize("escrito", ["hexagonal", "Hexagonal", "  HEXAGONAL  ", "hexagonal "])
    def test_ignora_mayusculas_y_espacios_de_sobra(self, escrito: str) -> None:
        q = pregunta(QuestionType.FILL_BLANK, correct_text_answer="hexagonal")

        assert grade_answer(q, respuesta(q, text_answer=escrito)).is_correct is True

    def test_los_espacios_de_en_medio_se_colapsan_pero_no_se_inventan(self) -> None:
        q = pregunta(QuestionType.FILL_BLANK, correct_text_answer="puertos y adaptadores")

        assert (
            grade_answer(q, respuesta(q, text_answer="puertos   y  adaptadores")).is_correct is True
        )
        # Pegar dos palabras no es lo mismo que separarlas.
        assert grade_answer(q, respuesta(q, text_answer="puertosy adaptadores")).is_correct is False

    def test_ignora_las_tildes(self) -> None:
        # Olvidar una tilde en un teclado ajeno no mide lo que se quiere medir.
        q = pregunta(QuestionType.FILL_BLANK, correct_text_answer="arquitectura")

        assert grade_answer(q, respuesta(q, text_answer="Arquitéctura")).is_correct is True

    def test_la_enie_se_conserva(self) -> None:
        # `año` y `ano` son palabras distintas.
        q = pregunta(QuestionType.FILL_BLANK, correct_text_answer="año")

        assert grade_answer(q, respuesta(q, text_answer="año")).is_correct is True
        assert grade_answer(q, respuesta(q, text_answer="AÑO")).is_correct is True
        assert grade_answer(q, respuesta(q, text_answer="ano")).is_correct is False

    def test_una_palabra_distinta_falla(self) -> None:
        q = pregunta(QuestionType.FILL_BLANK, correct_text_answer="hexagonal")

        assert grade_answer(q, respuesta(q, text_answer="monolitica")).is_correct is False


class TestDesarrollo:
    def test_no_se_califica_solo_y_no_es_un_cero(self) -> None:
        q = pregunta(QuestionType.ESSAY, puntos=5)

        resultado = grade_answer(q, respuesta(q, text_answer="Mi respuesta"))

        assert resultado.is_correct is None
        assert resultado.points is None

    def test_sin_responder_vale_cero_y_no_queda_pendiente(self) -> None:
        """No hay nada que el docente pueda calificar: antes quedaba «pendiente» para siempre."""
        q = pregunta(QuestionType.ESSAY, puntos=5)

        assert grade_answer(q, None).points == Decimal(0)

    def test_conserva_la_nota_que_puso_el_docente(self) -> None:
        q = pregunta(QuestionType.ESSAY, puntos=5)
        calificada = respuesta(q, text_answer="Mi respuesta").graded(None, Decimal("3.5"))

        assert grade_answer(q, calificada).points == Decimal("3.5")

    def test_con_la_nota_del_docente_el_examen_deja_de_ser_parcial(self) -> None:
        """AD-01: calificar el desarrollo completa la nota."""
        a = opcion_multiple()
        q = pregunta(QuestionType.ESSAY, puntos=3)
        marcada = respuesta(a, selected_option_id=a.options[0].id)

        antes = score_exam([a, q], [marcada, respuesta(q, text_answer="Texto")])
        despues = score_exam(
            [a, q], [marcada, respuesta(q, text_answer="Texto").graded(None, Decimal(2))]
        )

        assert antes.pending_manual is True
        assert despues.pending_manual is False
        assert despues.earned == antes.earned + Decimal(2)


class TestNotaManual:
    def test_acepta_entre_cero_y_lo_que_vale(self) -> None:
        q = pregunta(QuestionType.ESSAY, puntos=4)

        assert manual_grade(q, Decimal(0)) == Decimal(0)
        assert manual_grade(q, Decimal("2.555")) == Decimal("2.56")
        assert manual_grade(q, Decimal(4)) == Decimal(4)

    @pytest.mark.parametrize("nota", [Decimal(-1), Decimal("4.01"), Decimal("NaN")])
    def test_rechaza_fuera_de_rango(self, nota: Decimal) -> None:
        with pytest.raises(InvalidGradeError):
            manual_grade(pregunta(QuestionType.ESSAY, puntos=4), nota)

    def test_no_se_califica_a_mano_una_que_se_corrige_sola(self) -> None:
        with pytest.raises(InvalidGradeError, match="solo los desarrollos"):
            manual_grade(opcion_multiple(), Decimal(1))


def test_una_pregunta_sin_responder_vale_cero() -> None:
    q = opcion_multiple()

    resultado = grade_answer(q, None)

    assert resultado.is_correct is False
    assert resultado.points == Decimal(0)


class TestExamenCompleto:
    def test_suma_lo_ganado_y_el_maximo(self) -> None:
        a = opcion_multiple()
        b = pregunta(QuestionType.NUMERIC, puntos=3, correct_numeric_answer=Decimal(7))

        nota = score_exam(
            [a, b],
            [
                respuesta(a, selected_option_id=a.options[0].id),
                respuesta(b, numeric_answer=Decimal(8)),
            ],
        )

        assert nota.earned == Decimal(2)
        assert nota.maximum == Decimal(5)
        assert nota.pending_manual is False

    def test_con_un_desarrollo_la_nota_es_parcial(self) -> None:
        a = opcion_multiple()
        ensayo = pregunta(QuestionType.ESSAY, puntos=5)

        nota = score_exam(
            [a, ensayo],
            [
                respuesta(a, selected_option_id=a.options[0].id),
                respuesta(ensayo, text_answer="Texto"),
            ],
        )

        assert nota.earned == Decimal(2)
        # El maximo incluye el desarrollo: la nota es "2 de 7, y falta uno".
        assert nota.maximum == Decimal(7)
        assert nota.pending_manual is True

    def test_solo_registra_las_preguntas_que_se_contestaron(self) -> None:
        a = opcion_multiple()
        b = opcion_multiple()

        nota = score_exam([a, b], [respuesta(a, selected_option_id=a.options[0].id)])

        assert set(nota.by_question) == {a.id}
        assert nota.maximum == Decimal(4)

    def test_un_examen_sin_preguntas_vale_cero(self) -> None:
        nota = score_exam([], [])

        assert nota.earned == Decimal(0)
        assert nota.maximum == Decimal(0)


class TestNormalizar:
    def test_conserva_la_enie_y_quita_el_resto_de_tildes(self) -> None:
        assert normalize_text("  Ñandú   ESPAÑA ") == "ñandu españa"
