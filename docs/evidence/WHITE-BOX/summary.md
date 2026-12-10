# WHITE-BOX · Caminos básicos de las reglas críticas, con cobertura de ramas

**Tipo:** Caja blanca · **Resultado:** PASA · **Fecha:** 2026-12-10T17:45:15Z · **Commit:** `1ca3f61` (`feat/EN-037-registro-y-validaciones`)

## Cómo se reproduce

```bash
python tests/evidencia.py WHITE-BOX
```

Comando ejecutado en `services/api/`:

```bash
uv run -q --with pytest-cov pytest ../../tests/caja_blanca -v -p no:cacheprovider --rootdir ../../tests -o addopts= --cov=proctoring_api.domain --cov=proctoring_api.adapters.inbound.http.rate_limit --cov-branch --cov-report=term --junitxml=../../docs/evidence/WHITE-BOX/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `tests/caja_blanca/test_caja_blanca.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 83 | 83 | 0 | 0 | 0 | 0.36 s |

## Casos con su identificador

| ID | Técnica | Resultado | Descripción |
|---|---|---|---|
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-01 | Caminos básicos | passed | default_severity (V(G)=17): cada rama del match y cada umbral de duración, en el valor exacto y en el anterior. |
| CB-02 | Cobertura de decisiones | passed | Ningún tipo del enum event_type cae fuera del match (no hay camino que devuelva None). |
| CB-03 | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-03 | Caminos básicos | passed | risk_level (V(G)=3): los dos `if` en su límite (15 y 40) y el camino final. |
| CB-04 | Bucles (0 vueltas) | passed | Sin eventos, el bucle no entra: riesgo 0, nivel bajo y sin señales. |
| CB-05 | Bucles (1 vuelta) | passed | Una señal alta suma 25: riesgo medio con una sola señal en el desglose. |
| CB-06 | Cobertura de condición (min por señal) | passed | 100 salidas breves (1 punto cada una) se topan en 50: un tipo de señal no pesa más que MAX_POINTS_PER_SIGNAL. |
| CB-07 | Cobertura de condición (min total) | passed | Cuatro tipos de señal alta (4 × 50) se topan en 100. |
| CB-08 | Caminos básicos | passed | El desglose va de mayor a menor aporte (empate por nombre) y cada señal guarda su severidad máxima. |
| CB-09 | Caminos básicos | passed | Tres informes del mismo episodio cuentan una vez, con el más largo (rama `duration_ms > current`). |
| CB-10 | Caminos básicos | passed | Eventos sin episode_id toman la rama `continue` y pasan todos, en su orden. |
| CB-11 | Cobertura de condición | passed | Con la misma duración, la condición estricta (>) conserva el primer informe. |
| CB-12 | Cobertura de condición | passed | La clave es (tipo, episodio): el mismo id en dos tipos son dos episodios. |
| CB-13 | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-13 | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-13 | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-13 | Cobertura de condición | passed | Un episode_id vacío, de más de 64 caracteres o que no es texto se ignora: cada informe cuenta (no se pierde una señal). |
| CB-14 | Caminos básicos | passed | Lista vacía: sale por el primer `if` y devuelve []. |
| CB-15 | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-15 | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-15 | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-15 | Cobertura de condición | passed | `pool_size is not None and 0 < pool < len`: con None, 0, igual o mayor al total, cada sub-condición falsa da todas en orden. |
| CB-16 | Caminos básicos | passed | Con 0 < pool < total: sortea exactamente pool preguntas y las devuelve en el orden del docente. |
| CB-17 | Caminos básicos | passed | Con shuffle: el mismo estudiante recibe siempre el mismo orden (recarga) y otro estudiante uno distinto. |
| CB-18 | Caminos básicos | passed | Rama shuffle sin pool: baraja una copia; la lista del llamador queda intacta. |
| CB-19 | Caminos básicos | passed | grade_answer, rama MANUAL_TYPES: un desarrollo no se califica solo (None) y deja la nota pendiente. |
| CB-20 | Caminos básicos | passed | grade_answer con answer None: rama `else False`, cero puntos sin llamar a _is_correct. |
| CB-21 | Cobertura de condición | passed | `chosen is not None and chosen.is_correct`: correcta, incorrecta y opción inexistente. |
| CB-21 | Cobertura de condición | passed | `chosen is not None and chosen.is_correct`: correcta, incorrecta y opción inexistente. |
| CB-21 | Cobertura de condición | passed | `chosen is not None and chosen.is_correct`: correcta, incorrecta y opción inexistente. |
| CB-22 | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-22 | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-22 | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-22 | Cobertura de condición | passed | MULTIPLE_SELECT todo o nada: exactamente las correctas, quedarse corto, marcarlo todo y no marcar nada. |
| CB-23 | Cobertura de condición | passed | `bool(correctas)` falso: una pregunta mal armada sin correctas nunca da puntos, ni marcando nada. |
| CB-24 | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-24 | Caminos básicos | passed | NUMERIC: sin respuesta, exacta sin tolerancia, en el borde superior e inferior de la tolerancia y fuera por 0,01. |
| CB-25 | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-25 | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-25 | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-25 | Caminos básicos | passed | FILL_BLANK con normalize_text: ignora tildes, mayúsculas y espacios; conserva la ñ (año ≠ ano). |
| CB-26 | Caminos básicos | passed | normalize_text: el bucle de caracteres descarta tildes (combining) salvo la tilde de la ñ. |
| CB-27 | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-27 | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-27 | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-27 | Caminos básicos | passed | ExamScore.on_scale: rama `maximum <= 0` (sin dividir por cero) y redondeo HALF_UP a dos decimales. |
| CB-28 | Bucles | passed | score_exam recorre todas las preguntas para el máximo, pero solo registra corrección de las que tienen respuesta. |
| CB-29 | Caminos básicos | passed | VentanaDeslizante.admite: rama «hay sitio» las primeras N veces y rama «lleno» en la N+1, con espera ≥ 1 s. |
| CB-30 | Bucles | passed | El `while` que descarta marcas fuera de la ventana: pasado el minuto vuelve a admitir. |
| CB-31 | Caminos básicos | passed | Cada clave (persona) tiene su ventana: agotar la de una no afecta a otra. |
| CB-32 | Caminos básicos | passed | La semilla del sorteo no depende de PYTHONHASHSEED: los mismos ids dan el mismo examen entre procesos. |
| CB-33 | Cobertura de sentencias | passed | La rama que borra las claves vacías (para que el diccionario no crezca con cada IP) tiene que poder ejecutarse: tras vencer la ventana, las claves de quien no v |
| CB-34 | Valor límite (de mutación) | passed | Un pool de exactamente 1 sortea 1 pregunta: el límite inferior de `0 < pool_size` (un `1 <` sobrevivía). |
| CB-35 | Caminos básicos (de mutación) | passed | Dos bancos pueden repetir posiciones: con posiciones iguales el orden se desempata por id y no depende del orden de llegada. |
| CB-36 | Cobertura de condición (de mutación) | passed | `char == tilde and kept and kept[-1] == 'n'`: la tilde se quita sobre otras letras (ã) y otros acentos sobre la n se quitan (ń); solo sobrevive la de la ñ. |
| CB-36 | Cobertura de condición (de mutación) | passed | `char == tilde and kept and kept[-1] == 'n'`: la tilde se quita sobre otras letras (ã) y otros acentos sobre la n se quitan (ń); solo sobrevive la de la ñ. |
| CB-36 | Cobertura de condición (de mutación) | passed | `char == tilde and kept and kept[-1] == 'n'`: la tilde se quita sobre otras letras (ã) y otros acentos sobre la n se quitan (ń); solo sobrevive la de la ñ. |
| CB-37 | Caminos básicos (de mutación) | passed | score_exam guarda, para cada pregunta respondida, su corrección (acierto y puntos), no solo la clave. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/WHITE-BOX/`. Duración total de la corrida: 3.1 s; código de salida 0._
