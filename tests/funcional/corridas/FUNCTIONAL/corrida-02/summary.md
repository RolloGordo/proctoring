# FUNCTIONAL · Cada funcionalidad contra su requisito

**Tipo:** Funcionales · **Resultado:** PASA · **Fecha:** 2026-12-14T21:12:11Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** La API por HTTP contra el entorno aislado, un requisito por caso; sin cámara ni audio reales.


















## Cómo se reproduce

```bash
python tests/evidencia.py FUNCTIONAL --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with websockets==15.0.1 python -m pytest funcional -v -p no:cacheprovider -o addopts= --junitxml=funcional/corridas/FUNCTIONAL/corrida-02/junit.xml
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/funcional/test_funcional.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 28 | 28 | 0 | 0 | 0 | 71.78 s |

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| RF-01 | `test_rf01_curso_y_matricula` | Cursos | passed | El docente crea un curso, matricula a un estudiante por su correo y el estudiante ve el curso con sus exámenes. |
| RF-02 | `test_rf02_matricula_repetida_y_correo_desconocido` | Cursos | passed | Matricular dos veces al mismo estudiante no lo duplica, y un correo que no tiene cuenta da un error que lo explica. |
| RF-03 | `test_rf03_banco_asociado_al_examen` | Banco de preguntas | passed | Las preguntas de un banco asociado a un examen son las que recibe el estudiante. |
| RF-04 | `test_rf04_importar_qti[multiple_choice.xml]` | Importación QTI 2.1 | passed | Cada tipo de pregunta QTI (opción múltiple, V/F, numérica, con tolerancia, completar, desarrollo) se importa al banco con su tipo y su enunciado. |
| RF-04 | `test_rf04_importar_qti[true_false.xml]` | Importación QTI 2.1 | passed | Cada tipo de pregunta QTI (opción múltiple, V/F, numérica, con tolerancia, completar, desarrollo) se importa al banco con su tipo y su enunciado. |
| RF-04 | `test_rf04_importar_qti[numeric.xml]` | Importación QTI 2.1 | passed | Cada tipo de pregunta QTI (opción múltiple, V/F, numérica, con tolerancia, completar, desarrollo) se importa al banco con su tipo y su enunciado. |
| RF-04 | `test_rf04_importar_qti[numeric_tolerance.xml]` | Importación QTI 2.1 | passed | Cada tipo de pregunta QTI (opción múltiple, V/F, numérica, con tolerancia, completar, desarrollo) se importa al banco con su tipo y su enunciado. |
| RF-04 | `test_rf04_importar_qti[fill_blank.xml]` | Importación QTI 2.1 | passed | Cada tipo de pregunta QTI (opción múltiple, V/F, numérica, con tolerancia, completar, desarrollo) se importa al banco con su tipo y su enunciado. |
| RF-04 | `test_rf04_importar_qti[essay.xml]` | Importación QTI 2.1 | passed | Cada tipo de pregunta QTI (opción múltiple, V/F, numérica, con tolerancia, completar, desarrollo) se importa al banco con su tipo y su enunciado. |
| RF-05 | `test_rf05_qti_vista_previa_no_guarda` | Importación QTI 2.1 | passed | La vista previa (dry_run) no guarda nada en el banco, y un XML que no es QTI se rechaza con un mensaje. |
| RF-05b | `test_rf05b_qti_vista_previa_muestra` | Importación QTI 2.1 | passed | La vista previa muestra las preguntas que se importarían, para revisarlas antes de guardarlas. |
| RF-06 | `test_rf06_calificacion_automatica[True-42-20.0]` | Calificación | passed | Al entregar, la nota se calcula sola sobre 20: todo bien 20; todo mal 0; la numérica acepta su tolerancia (42,4 vale) y fuera de ella no puntúa. |
| RF-06 | `test_rf06_calificacion_automatica[False-13-0.0]` | Calificación | passed | Al entregar, la nota se calcula sola sobre 20: todo bien 20; todo mal 0; la numérica acepta su tolerancia (42,4 vale) y fuera de ella no puntúa. |
| RF-06 | `test_rf06_calificacion_automatica[True-42.4-20.0]` | Calificación | passed | Al entregar, la nota se calcula sola sobre 20: todo bien 20; todo mal 0; la numérica acepta su tolerancia (42,4 vale) y fuera de ella no puntúa. |
| RF-06 | `test_rf06_calificacion_automatica[True-43-10.0]` | Calificación | passed | Al entregar, la nota se calcula sola sobre 20: todo bien 20; todo mal 0; la numérica acepta su tolerancia (42,4 vale) y fuera de ella no puntúa. |
| RF-07 | `test_rf07_revision_de_respuestas` | Revisión tras entregar | passed | La clave solo se muestra si el docente la habilitó, el estudiante entregó y el examen terminó para todos. |
| RF-08 | `test_rf08_codigo_oculto_hasta_empezar` | Código al empezar | passed | Con «mostrar el código solo al empezar», el código no aparece (ni al docente) antes de la hora de inicio. |
| RF-09 | `test_rf09_aleatorizacion_preguntas_propias` | Aleatorización | passed | En un examen con preguntas escritas en el editor y «preguntas aleatorias» activado (el valor por defecto), estudiantes distintos reciben órdenes distintos. |
| RF-09b | `test_rf09b_aleatorizacion_con_banco` | Aleatorización | passed | En un examen que toma sus preguntas de un banco, estudiantes distintos reciben órdenes distintos; sin aleatorizar, el orden del banco. |
| RF-10 | `test_rf10_pool_preguntas_propias` | Pool de preguntas | passed | Con un pool de 3 sobre 8 preguntas escritas en el editor, cada estudiante recibe exactamente 3. |
| RF-10b | `test_rf10b_pool_con_banco` | Pool de preguntas | passed | Con un banco de 8 y un pool de 3, cada estudiante recibe exactamente 3 del banco, no siempre las mismas. |
| RF-11 | `test_rf11_editar_y_cancelar` | Edición del examen | passed | El docente cambia título y duración de un examen programado; al cancelarlo queda cancelado y deja de aceptar ingresos. |
| RF-12 | `test_rf12_limite_de_actividad_sospechosa` | Límite de actividad sospechosa | passed | Con un límite de 2, al pasarlo el docente ve al estudiante marcado «sobre el límite», y aun así el estudiante puede entregar (el sistema no anula). |
| RF-13 | `test_rf13_un_solo_intento` | Intentos | passed | Con un intento, quien entregó no puede volver a empezar el examen aunque vuelva a escribir el código. |
| RF-14 | `test_rf14_mis_examenes` | Panel del estudiante | passed | El estudiante ve sus exámenes; tras entregar, el examen aparece como entregado con su nota. |
| RF-15 | `test_rf15_decision_visible_al_estudiante` | Decisión del docente | passed | La decisión y su justificación quedan registradas y el estudiante puede consultarla sobre su examen. |
| RF-16 | `test_rf16_caso_completo_para_el_docente` | Revisión del caso | passed | El caso de un estudiante reúne su participación, su línea de tiempo de señales con hora, sus alertas y su riesgo desglosado. |
| RF-17 | `test_rf17_multiples_correctas` | Tipos de pregunta | passed | Una pregunta de varias correctas solo da el puntaje completo si se marcan todas las correctas y ninguna incorrecta. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/funcional/corridas/FUNCTIONAL/corrida-02/`. Duración total de la corrida: 73.1 s; código de salida 0._
