# BLACK-BOX · La API desde fuera: particiones, valores límite, tablas de decisión

**Tipo:** Caja negra · **Resultado:** PASA · **Fecha:** 2026-12-14T21:30:55Z · **Commit:** `99c8cb4` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Solo la API por HTTP contra el entorno aislado; sin web, cámara ni audio.
















## Cómo se reproduce

```bash
python tests/evidencia.py BLACK-BOX --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with websockets==15.0.1 python -m pytest caja_negra/test_caja_negra.py -v -p no:cacheprovider -o addopts= --junitxml=caja_negra/corridas/BLACK-BOX/corrida-04/junit.xml
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/caja_negra/test_caja_negra.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 105 | 105 | 0 | 0 | 0 | 41.86 s |

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| CN-01 | `test_cn01_sin_token` | PE | passed | Sin cabecera Authorization, un endpoint protegido responde 401 (SPEC-001 CA-2). |
| CN-02 | `test_cn02_token_basura` | PE | passed | Un token que no es JWT responde 401 (SPEC-001 CA-3). |
| CN-03 | `test_cn03_token_alg_none` | AE | passed | Un JWT con alg=none (sin firma) responde 401. |
| CN-04 | `test_cn04_token_vencido` | VL | passed | Un token bien firmado pero vencido hace 1 h responde 401 con un mensaje (SPEC-001 CA-3). |
| CN-05 | `test_cn05_estudiante_en_panel_docente` | PE | passed | Un estudiante que pide la lista de exámenes del docente recibe 403 (SPEC-001 CA-1). |
| CN-06 | `test_cn06_estudiante_no_crea_examen` | PE | passed | Un estudiante no puede crear un examen: 403. |
| CN-07 | `test_cn07_docente_ajeno` | PE | passed | Un docente no ve la sala de espera del examen de otro docente (403 o 404). |
| CN-08 | `test_cn08_docente_lista_sus_examenes` | PE | passed | Un docente con token válido lista sus exámenes: 200 y el creado aparece. |
| CN-09 | `test_cn09_limites_de_sesion[campos0-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos1-400]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos2-400]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos3-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos4-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos5-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos6-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos7-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos8-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos9-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos10-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos11-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos12-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos13-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos14-400]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos15-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos16-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos17-201]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-09 | `test_cn09_limites_de_sesion[campos18-422]` | VL | passed | Título 3–200 con al menos 3 letras o dígitos, duración 1–300 min, tolerancia 0–60 min y no mayor que la duración, intentos 1–10: el límite se acepta (201) y uno |
| CN-10 | `test_cn10_presets[strict]` | PE | passed | Los presets strict, standard y basic se aceptan (201); un valor fuera del catálogo se rechaza (422). |
| CN-10 | `test_cn10_presets[standard]` | PE | passed | Los presets strict, standard y basic se aceptan (201); un valor fuera del catálogo se rechaza (422). |
| CN-10 | `test_cn10_presets[basic]` | PE | passed | Los presets strict, standard y basic se aceptan (201); un valor fuera del catálogo se rechaza (422). |
| CN-10 | `test_cn10_presets[intermedio]` | PE | passed | Los presets strict, standard y basic se aceptan (201); un valor fuera del catálogo se rechaza (422). |
| CN-10 | `test_cn10_presets[]` | PE | passed | Los presets strict, standard y basic se aceptan (201); un valor fuera del catálogo se rechaza (422). |
| CN-11 | `test_cn11_codigo_unico` | PE | passed | Cada sesión recibe un access_code, distinto entre sesiones (SPEC-002 CA-1). |
| CN-12 | `test_cn12_modulos_guardados` | PE | passed | Un examen custom guarda exactamente los módulos que eligió el docente (SPEC-002 CA-2). |
| CN-13 | `test_cn13_campo_desconocido` | AE | passed | Un JSON mal formado responde 422, no 500. |
| CN-14 | `test_cn14_codigo_limites[abc-422]` | VL | passed | El código tiene 4–16 caracteres: con 3 o 17 es 422; uno de longitud válida que no existe es 400 con un mensaje que dice qué hacer. |
| CN-14 | `test_cn14_codigo_limites[xxxxxxxxxxxxxxxxx-422]` | VL | passed | El código tiene 4–16 caracteres: con 3 o 17 es 422; uno de longitud válida que no existe es 400 con un mensaje que dice qué hacer. |
| CN-14 | `test_cn14_codigo_limites[ZZZZ-400]` | VL | passed | El código tiene 4–16 caracteres: con 3 o 17 es 422; uno de longitud válida que no existe es 400 con un mensaje que dice qué hacer. |
| CN-14 | `test_cn14_codigo_limites[ZZZZZZZZZZZZZZZZ-400]` | VL | passed | El código tiene 4–16 caracteres: con 3 o 17 es 422; uno de longitud válida que no existe es 400 con un mensaje que dice qué hacer. |
| CN-15 | `test_cn15_ingreso_valido` | PE | passed | Con un código vigente el estudiante ve el examen sin las preguntas (200) (SPEC-002 CA-3). |
| CN-16 | `test_cn16_examen_terminado` | TE | passed | Un estudiante no puede entrar a una sesión que ya terminó (SPEC-002 CA-4). |
| CN-17 | `test_cn17_examen_cancelado` | TE | passed | Tras cancelar el examen, el código deja de servir para matricularse. |
| CN-18 | `test_cn18_consentimiento_obligatorio` | TD | passed | Sin aceptar la supervisión (false o ausente) no hay matrícula; con true sí. |
| CN-19 | `test_cn19_limite_intentos_codigo` | VL | passed | Hasta 10 intentos de código por minuto se atienden; el 11.º recibe 429 (protección de fuerza bruta). |
| CN-20 | `test_cn20_sin_admision_no_hay_preguntas` | TE | passed | Matriculado pero sin admitir: no puede descargar las preguntas (estado «en espera»). |
| CN-21 | `test_cn21_admitido_rinde` | TE | passed | Admitido: ve las preguntas sin las respuestas correctas y puede guardar respuestas. |
| CN-22 | `test_cn22_entrega_unica` | TE | passed | Tras entregar, no se puede volver a responder ni entregar de nuevo. |
| CN-23 | `test_cn23_respuesta_a_pregunta_ajena` | AE | passed | Responder con el id de una pregunta de otro examen se rechaza (4xx), no se guarda. |
| CN-24 | `test_cn24_lote_respuestas_limites` | VL | passed | Un lote de respuestas vacío (0) se rechaza con 422; el máximo es 200 y 201 se rechaza. |
| CN-25 | `test_cn25_cantidad_de_preguntas[0-422]` | VL | passed | Se agregan de 1 a 50 preguntas por petición: 0 y 51 se rechazan (422). |
| CN-25 | `test_cn25_cantidad_de_preguntas[1-201]` | VL | passed | Se agregan de 1 a 50 preguntas por petición: 0 y 51 se rechazan (422). |
| CN-25 | `test_cn25_cantidad_de_preguntas[50-201]` | VL | passed | Se agregan de 1 a 50 preguntas por petición: 0 y 51 se rechazan (422). |
| CN-25 | `test_cn25_cantidad_de_preguntas[51-422]` | VL | passed | Se agregan de 1 a 50 preguntas por petición: 0 y 51 se rechazan (422). |
| CN-26 | `test_cn26_puntaje[-0.01-422]` | VL | passed | El puntaje de una pregunta va de 0 a 100: −0,01 y 100,01 se rechazan. |
| CN-26 | `test_cn26_puntaje[0-201]` | VL | passed | El puntaje de una pregunta va de 0 a 100: −0,01 y 100,01 se rechazan. |
| CN-26 | `test_cn26_puntaje[100-201]` | VL | passed | El puntaje de una pregunta va de 0 a 100: −0,01 y 100,01 se rechazan. |
| CN-26 | `test_cn26_puntaje[100.01-422]` | VL | passed | El puntaje de una pregunta va de 0 a 100: −0,01 y 100,01 se rechazan. |
| CN-27 | `test_cn27_modulo_apagado[gaze_away-True]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[face_absent-True]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[extra_person-True]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[focus_lost-False]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[extra_display-False]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[suspicious_process-False]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[speech_detected-False]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-27 | `test_cn27_modulo_apagado[copy_attempt-False]` | TD | passed | En un examen custom con solo mirada y persona adicional: sus señales se aceptan (201) y las de módulos apagados se rechazan (400). |
| CN-28 | `test_cn28_severidad[focus_lost-4999-low]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[focus_lost-5000-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[focus_lost-29999-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[focus_lost-30000-high]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[face_absent-4999-low]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[face_absent-5000-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[face_absent-14999-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[face_absent-15000-high]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[gaze_away-9999-low]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[gaze_away-10000-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[extra_person-0-high]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[suspicious_process-0-high]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[extra_display-0-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-28 | `test_cn28_severidad[speech_detected-1500-medium]` | VL | passed | La severidad cambia exactamente en los umbrales publicados: foco 5 s/30 s, rostro 5 s/15 s, mirada 10 s; persona adicional y procesos, alta; hablar, media. |
| CN-29 | `test_cn29_evento_invalido[cambio0-422]` | PE | passed | Clases inválidas del contrato de evento: duración negativa, tipo fuera del catálogo, UUID mal formado, fecha no ISO-8601 o ruta de evidencia enorme dan 422. |
| CN-29 | `test_cn29_evento_invalido[cambio1-422]` | PE | passed | Clases inválidas del contrato de evento: duración negativa, tipo fuera del catálogo, UUID mal formado, fecha no ISO-8601 o ruta de evidencia enorme dan 422. |
| CN-29 | `test_cn29_evento_invalido[cambio2-422]` | PE | passed | Clases inválidas del contrato de evento: duración negativa, tipo fuera del catálogo, UUID mal formado, fecha no ISO-8601 o ruta de evidencia enorme dan 422. |
| CN-29 | `test_cn29_evento_invalido[cambio3-422]` | PE | passed | Clases inválidas del contrato de evento: duración negativa, tipo fuera del catálogo, UUID mal formado, fecha no ISO-8601 o ruta de evidencia enorme dan 422. |
| CN-29 | `test_cn29_evento_invalido[cambio4-422]` | PE | passed | Clases inválidas del contrato de evento: duración negativa, tipo fuera del catálogo, UUID mal formado, fecha no ISO-8601 o ruta de evidencia enorme dan 422. |
| CN-30 | `test_cn30_evento_suplantado` | AE | passed | Un estudiante no puede mandar señales a nombre de otro (student_id ajeno): 403. |
| CN-31 | `test_cn31_evento_sin_matricula` | TE | passed | Un estudiante que no está matriculado en el examen no puede mandar señales (4xx). |
| CN-32 | `test_cn32_eventos_inmutables` | PE | passed | Los eventos no se editan ni se borran: PUT y DELETE sobre /events responden 405 (SPEC-009 CA-6). |
| CN-33 | `test_cn33_riesgo_desglosado` | PE | passed | El riesgo del estudiante viene desglosado por señal, no como un número suelto (SPEC-009 CA-1). |
| CN-34 | `test_cn34_alerta_registrada` | PE | passed | Una señal de severidad alta crea una alerta visible para el docente del examen. |
| CN-35 | `test_cn35_justificacion[-False]` | VL | passed | La decisión exige justificación de al menos 10 caracteres (9 se rechaza, 10 se acepta) y como máximo 2000 (SPEC-009 CA-4). |
| CN-35 | `test_cn35_justificacion[123456789-False]` | VL | passed | La decisión exige justificación de al menos 10 caracteres (9 se rechaza, 10 se acepta) y como máximo 2000 (SPEC-009 CA-4). |
| CN-35 | `test_cn35_justificacion[1234567890-True]` | VL | passed | La decisión exige justificación de al menos 10 caracteres (9 se rechaza, 10 se acepta) y como máximo 2000 (SPEC-009 CA-4). |
| CN-35 | `test_cn35_justificacion[justificacion3-True]` | VL | passed | La decisión exige justificación de al menos 10 caracteres (9 se rechaza, 10 se acepta) y como máximo 2000 (SPEC-009 CA-4). |
| CN-35 | `test_cn35_justificacion[justificacion4-False]` | VL | passed | La decisión exige justificación de al menos 10 caracteres (9 se rechaza, 10 se acepta) y como máximo 2000 (SPEC-009 CA-4). |
| CN-36 | `test_cn36_tipos_de_decision[confirmed]` | PE | passed | Solo existen confirmed, dismissed y retake; cualquier otro valor (p. ej. annulled) da 422. |
| CN-36 | `test_cn36_tipos_de_decision[dismissed]` | PE | passed | Solo existen confirmed, dismissed y retake; cualquier otro valor (p. ej. annulled) da 422. |
| CN-36 | `test_cn36_tipos_de_decision[retake]` | PE | passed | Solo existen confirmed, dismissed y retake; cualquier otro valor (p. ej. annulled) da 422. |
| CN-36 | `test_cn36_tipos_de_decision[annulled]` | PE | passed | Solo existen confirmed, dismissed y retake; cualquier otro valor (p. ej. annulled) da 422. |
| CN-37 | `test_cn37_estudiante_no_decide` | PE | passed | Un estudiante no puede registrar decisiones sobre su propio caso: 403. |
| CN-38 | `test_cn38_nunca_anula_solo` | TE | passed | Con 20 señales altas el estudiante sigue pudiendo entregar y no existe decisión: el sistema no anula por su cuenta (SPEC-009 CA-5). |
| CN-39 | `test_cn39_uuid_mal_formado_en_ruta` | AE | passed | Un id que no es UUID en la ruta responde 422, no 500. |
| CN-40 | `test_cn40_examen_inexistente` | AE | passed | Un UUID válido que no existe responde 403, igual que uno ajeno: no revela si el examen existe. |
| CN-41 | `test_cn41_inyeccion_sql_en_codigo` | AE | passed | Un código de acceso con inyección SQL se trata como texto: se responde «no existe» (400), nunca 500 ni un examen. |
| CN-42 | `test_cn42_titulo_con_html` | AE | passed | Un título con <script> se guarda y se devuelve como texto, idéntico (la web lo escapa al mostrarlo). |
| CN-43 | `test_cn43_salud` | PE | passed | /health responde 200 sin token e informa que la autenticación está activada. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/caja_negra/corridas/BLACK-BOX/corrida-04/`. Duración total de la corrida: 44.2 s; código de salida 0._
