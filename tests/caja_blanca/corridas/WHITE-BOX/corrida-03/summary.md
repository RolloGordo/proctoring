# WHITE-BOX · Caminos básicos de las reglas críticas, con cobertura de ramas

**Tipo:** Caja blanca · **Resultado:** PASA · **Fecha:** 2026-12-14T21:05:40Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Las reglas críticas del dominio y el limitador de peticiones, aisladas, con cobertura de ramas.

















## Cómo se reproduce

```bash
python tests/evidencia.py WHITE-BOX --corridas 1
```

Comando ejecutado en `services/api/`:

```bash
uv run -q --with pytest-cov pytest ../../tests/caja_blanca -v -p no:cacheprovider --rootdir ../../tests -o addopts= --cov=proctoring_api.domain --cov=proctoring_api.adapters.inbound.http.rate_limit --cov-branch --cov-report=term --junitxml=../../tests/caja_blanca/corridas/WHITE-BOX/corrida-03/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `tests/caja_blanca/test_caja_blanca.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 83 | 83 | 0 | 0 | 0 | 0.39 s |

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| CB-01 | `test_cb01_severidad_todos_los_caminos[C1]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C2]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C3]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C4]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C5]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C6]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C7]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C8]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C9]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C10]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C11]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C12]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C13]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C14]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C15]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C16]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C17]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C18]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | `test_cb01_severidad_todos_los_caminos[C19]` | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-02 | `test_cb02_severidad_cubre_todo_el_catalogo` | Cobertura de decisiones | passed | Ningún tipo del enum event_type cae fuera del match (no hay camino que devuelva None). |
| CB-03 | `test_cb03_nivel_de_riesgo[0-low]` | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | `test_cb03_nivel_de_riesgo[14-low]` | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | `test_cb03_nivel_de_riesgo[15-medium]` | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | `test_cb03_nivel_de_riesgo[39-medium]` | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | `test_cb03_nivel_de_riesgo[40-high]` | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | `test_cb03_nivel_de_riesgo[100-high]` | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-04 | `test_cb04_riesgo_sin_eventos` | Bucles (0 vueltas) | passed | Sin eventos, el bucle no entra: riesgo 0, nivel bajo y sin señales. |
| CB-05 | `test_cb05_riesgo_una_senal` | Bucles (1 vuelta) | passed | Una señal alta suma 25: riesgo medio con una sola señal en el desglose. |
| CB-06 | `test_cb06_tope_por_senal` | Cobertura de condición (min por señal) | passed | 100 salidas breves (1 punto cada una) se topan en 50: un tipo de señal no pesa más que MAX_POINTS_PER_SIGNAL. |
| CB-07 | `test_cb07_tope_total` | Cobertura de condición (min total) | passed | Cuatro tipos de señal alta (4 × 50) se topan en 100. |
| CB-08 | `test_cb08_desglose_ordenado_y_maxima_severidad` | Caminos básicos | passed | El desglose va de mayor a menor aporte (empate por nombre) y cada señal guarda su severidad máxima. |
| CB-09 | `test_cb09_episodio_cuenta_una_vez` | Caminos básicos | passed | Tres informes del mismo episodio cuentan una vez, con el más largo (rama `duration_ms > current`). |
| CB-10 | `test_cb10_sin_episodio_pasan_todos` | Caminos básicos | passed | Eventos sin episode_id toman la rama `continue` y pasan todos, en su orden. |
| CB-11 | `test_cb11_empate_conserva_el_primero` | Cobertura de condición | passed | Con la misma duración, la condición estricta (>) conserva el primer informe. |
| CB-12 | `test_cb12_mismo_episodio_distinto_tipo` | Cobertura de condición | passed | La clave es (tipo, episodio): el mismo id en dos tipos son dos episodios. |
| CB-13 | `test_cb13_episode_id_invalido_se_ignora[]` | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-13 | `test_cb13_episode_id_invalido_se_ignora[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]` | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-13 | `test_cb13_episode_id_invalido_se_ignora[123]` | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-13 | `test_cb13_episode_id_invalido_se_ignora[raro3]` | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-14 | `test_cb14_sin_preguntas` | Caminos básicos | passed | Lista vacía: sale por el primer `if` y devuelve []. |
| CB-15 | `test_cb15_pool_que_no_recorta[None]` | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-15 | `test_cb15_pool_que_no_recorta[0]` | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-15 | `test_cb15_pool_que_no_recorta[8]` | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-15 | `test_cb15_pool_que_no_recorta[20]` | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-16 | `test_cb16_pool_recorta_y_conserva_orden` | Caminos básicos | passed | Con 0 < pool < total: sortea exactamente pool preguntas y las devuelve en el orden del docente. |
| CB-17 | `test_cb17_mezcla_determinista_por_matricula` | Caminos básicos | passed | Con shuffle: el mismo estudiante recibe siempre el mismo orden (recarga) y otro estudiante uno distinto. |
| CB-18 | `test_cb18_mezcla_no_altera_la_entrada` | Caminos básicos | passed | Rama shuffle sin pool: baraja una copia; la lista del llamador queda intacta. |
| CB-19 | `test_cb19_desarrollo_queda_para_el_docente` | Caminos básicos | passed | grade_answer, rama MANUAL_TYPES: un desarrollo no se califica solo (None) y deja la nota pendiente. |
| CB-20 | `test_cb20_sin_respuesta_vale_cero` | Caminos básicos | passed | grade_answer con answer None: rama `else False`, cero puntos sin llamar a _is_correct. |
| CB-21 | `test_cb21_opcion_unica[0-True]` | Cobertura de condición | passed | `chosen is not None and chosen.is_correct`: correcta, incorrecta y opción inexistente. |
| CB-21 | `test_cb21_opcion_unica[1-False]` | Cobertura de condición | passed | `chosen is not None and chosen.is_correct`: correcta, incorrecta y opción inexistente. |
| CB-21 | `test_cb21_opcion_unica[None-False]` | Cobertura de condición | passed | `chosen is not None and chosen.is_correct`: correcta, incorrecta y opción inexistente. |
| CB-22 | `test_cb22_varias_correctas[marcadas0-True]` | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-22 | `test_cb22_varias_correctas[marcadas1-False]` | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-22 | `test_cb22_varias_correctas[marcadas2-False]` | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-22 | `test_cb22_varias_correctas[marcadas3-False]` | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-23 | `test_cb23_varias_sin_ninguna_correcta` | Cobertura de condición | passed | `bool(correctas)` falso: una pregunta mal armada sin correctas nunca da puntos, ni marcando nada. |
| CB-24 | `test_cb24_numerica[10-None-True]` | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | `test_cb24_numerica[10.5-0.5-True]` | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | `test_cb24_numerica[10.51-0.5-False]` | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | `test_cb24_numerica[9.5-0.5-True]` | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | `test_cb24_numerica[None-None-False]` | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-25 | `test_cb25_completar[  \xc1rbol   binario -True]` | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-25 | `test_cb25_completar[ARBOL BINARIO-True]` | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-25 | `test_cb25_completar[a\xf1o-False]` | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-25 | `test_cb25_completar[None-False]` | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-26 | `test_cb26_normalizar_texto` | Caminos básicos | passed | normalize_text: el bucle de caracteres descarta tildes (combining) salvo la tilde de la ñ. |
| CB-27 | `test_cb27_escala_sobre_20[0-0-0]` | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-27 | `test_cb27_escala_sobre_20[1-3-6.67]` | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-27 | `test_cb27_escala_sobre_20[1-8-2.50]` | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-27 | `test_cb27_escala_sobre_20[2-3-13.33]` | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-28 | `test_cb28_score_exam_registra_solo_lo_respondido` | Bucles | passed | score_exam recorre todas las preguntas para el máximo, pero solo registra corrección de las que tienen respuesta. |
| CB-29 | `test_cb29_ventana_admite_hasta_el_limite` | Caminos básicos | passed | VentanaDeslizante.admite: rama «hay sitio» las primeras N veces y rama «lleno» en la N+1, con espera ≥ 1 s. |
| CB-30 | `test_cb30_ventana_descarta_lo_viejo` | Bucles | passed | El `while` que descarta marcas fuera de la ventana: pasado el minuto vuelve a admitir. |
| CB-31 | `test_cb31_ventana_por_clave` | Caminos básicos | passed | Cada clave (persona) tiene su ventana: agotar la de una no afecta a otra. |
| CB-32 | `test_cb32_semilla_estable` | Caminos básicos | passed | La semilla del sorteo no depende de PYTHONHASHSEED: los mismos ids dan el mismo examen entre procesos. |
| CB-33 | `test_cb33_ventana_libera_claves_vencidas` | Cobertura de sentencias | passed | La rama que borra las claves vacías (para que el diccionario no crezca con cada IP) tiene que poder ejecutarse: tras vencer la ventana, las claves de quien no v |
| CB-34 | `test_cb34_pool_de_una_pregunta` | Valor límite (de mutación) | passed | Un pool de exactamente 1 sortea 1 pregunta: el límite inferior de `0 < pool_size` (un `1 <` sobrevivía). |
| CB-35 | `test_cb35_desempate_por_id_con_posiciones_iguales` | Caminos básicos (de mutación) | passed | Dos bancos pueden repetir posiciones: con posiciones iguales el orden se desempata por id y no depende del orden de llegada. |
| CB-36 | `test_cb36_solo_la_tilde_de_la_ene[S\xe3o Tom\xe9-sao tome]` | Cobertura de condición (de mutación) | passed | `char == tilde and kept and kept[-1] == 'n'`: la tilde se quita sobre otras letras (ã) y otros acentos sobre la n se quitan (ń); solo sobrevive la de la ñ. |
| CB-36 | `test_cb36_solo_la_tilde_de_la_ene[\u0144andu-nandu]` | Cobertura de condición (de mutación) | passed | `char == tilde and kept and kept[-1] == 'n'`: la tilde se quita sobre otras letras (ã) y otros acentos sobre la n se quitan (ń); solo sobrevive la de la ñ. |
| CB-36 | `test_cb36_solo_la_tilde_de_la_ene[Pe\xf1a-pe\xf1a]` | Cobertura de condición (de mutación) | passed | `char == tilde and kept and kept[-1] == 'n'`: la tilde se quita sobre otras letras (ã) y otros acentos sobre la n se quitan (ń); solo sobrevive la de la ñ. |
| CB-37 | `test_cb37_correccion_por_pregunta` | Caminos básicos (de mutación) | passed | score_exam guarda, para cada pregunta respondida, su corrección (acierto y puntos), no solo la clave. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/caja_blanca/corridas/WHITE-BOX/corrida-03/`. Duración total de la corrida: 3.2 s; código de salida 0._
