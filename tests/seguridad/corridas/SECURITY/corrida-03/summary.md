# SECURITY · Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones

**Tipo:** Seguridad · **Resultado:** FALLA · **Fecha:** 2026-12-14T21:16:25Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** La API, PostgREST y Auth del entorno aislado, con tokens reales y falsos; sin web.


















## Cómo se reproduce

```bash
python tests/evidencia.py SECURITY --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with websockets==15.0.1 python -m pytest seguridad -v -p no:cacheprovider -o addopts= --junitxml=seguridad/corridas/SECURITY/corrida-03/junit.xml
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/seguridad/test_seguridad.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 41 | 32 | 9 | 0 | 0 | 12.34 s |

### Casos que fallan

- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios0-contrase\xf1a de menos de 8]`: AssertionError: contraseña de menos de 8: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios1-contrase\xf1a sin n\xfameros]`: AssertionError: contraseña sin números: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios2-nombre con HTML]`: AssertionError: nombre con HTML: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios3-nombre de una sola palabra]`: AssertionError: nombre de una sola palabra: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios4-correo inv\xe1lido]`: AssertionError: correo inválido: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios5-rol que no existe]`: AssertionError: rol que no existe: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios6-campo extra]`: AssertionError: campo extra: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec12_registro_valida_entradas[cambios7-c\xf3digo de estudiante con letras]`: AssertionError: código de estudiante con letras: HTTP 429 {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}
- `seguridad.test_seguridad::test_sec13_registro_no_duplica_ni_escala`: AssertionError: {"detail":"Demasiadas peticiones. El limite es 20 peticiones cada 60 s. Intentalo de nuevo en 43 s."}

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[exam_sessions-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[session_participants-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[decisions-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[answers-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[events-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[courses-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-01 | `test_sec01_estudiante_no_escribe_en_la_base[risk_scores-<lambda>]` | Control de acceso (OWASP A01) | passed | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía cre |
| SEC-02 | `test_sec02_estudiante_no_se_cambia_el_rol` | Escalada de privilegios | passed | Un estudiante no puede ponerse rol docente editando su perfil por PostgREST. |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[answers]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[questions]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[question_options]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[courses]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[course_enrollments]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[decisions]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[reference_faces]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-03 | `test_sec03_estudiante_no_lee_tablas_privadas[audio_analyses]` | Exposición de datos (OWASP A01) | passed | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión ( |
| SEC-04 | `test_sec04_sin_sesion_no_se_lee_nada[profiles]` | Exposición de datos | passed | Con solo la clave pública (sin iniciar sesión) no se lee ninguna tabla. |
| SEC-04 | `test_sec04_sin_sesion_no_se_lee_nada[exam_sessions]` | Exposición de datos | passed | Con solo la clave pública (sin iniciar sesión) no se lee ninguna tabla. |
| SEC-04 | `test_sec04_sin_sesion_no_se_lee_nada[events]` | Exposición de datos | passed | Con solo la clave pública (sin iniciar sesión) no se lee ninguna tabla. |
| SEC-04 | `test_sec04_sin_sesion_no_se_lee_nada[alerts]` | Exposición de datos | passed | Con solo la clave pública (sin iniciar sesión) no se lee ninguna tabla. |
| SEC-05 | `test_sec05_estudiante_no_ve_eventos_ajenos` | Aislamiento entre estudiantes | passed | Lo que se le concede leer (eventos, para Realtime) lo filtra RLS: un estudiante no ve los eventos de otro. |
| SEC-06 | `test_sec06_matricula_exige_el_codigo` | Control de acceso | passed | Matricularse con solo el id del examen (sin su código) se rechaza; con el código, entra (AT-09). |
| SEC-07 | `test_sec07_subida_solo_para_matriculados` | Control de acceso | passed | La URL firmada para subir evidencia solo se da a quien está matriculado en ese examen (AS-H03). |
| SEC-08 | `test_sec08_token_falso_se_rechaza` | Autenticación (OWASP A07) | passed | Un token con firma inventada, aunque lleve el id de un usuario real, recibe 401. |
| SEC-09 | `test_sec09_tokens_falsos_no_bloquean_a_otro` | Denegación de servicio dirigida | passed | Tokens falsos con el id de la víctima no agotan su límite de peticiones: se cuentan por IP, no por el `sub` sin verificar (AS-H07). |
| SEC-10 | `test_sec10_estudiante_no_usa_rutas_de_docente` | Control de acceso por rol | passed | Un estudiante no lista participantes, ni crea exámenes, ni registra decisiones. |
| SEC-11 | `test_sec11_preguntas_sin_respuestas` | Exposición de datos | passed | Las preguntas que recibe el estudiante no llevan la respuesta correcta en ninguna forma. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios0-contrase\xf1a de menos de 8]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios1-contrase\xf1a sin n\xfameros]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios2-nombre con HTML]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios3-nombre de una sola palabra]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios4-correo inv\xe1lido]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios5-rol que no existe]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios6-campo extra]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-12 | `test_sec12_registro_valida_entradas[cambios7-c\xf3digo de estudiante con letras]` | Validación de entradas (OWASP A03) | failed | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta. |
| SEC-13 | `test_sec13_registro_no_duplica_ni_escala` | Registro | failed | Una cuenta nueva queda con el rol pedido (docente o estudiante), un correo repetido da 409, y el registro no devuelve tokens ni contraseñas. |
| SEC-14 | `test_sec14_textos_maliciosos_se_guardan_tal_cual['; DROP TABLE exam_sessions; --]` | Inyección (OWASP A03) | passed | Un título con SQL, HTML o plantillas se guarda como texto literal: ni error 500 ni interpretación. |
| SEC-14 | `test_sec14_textos_maliciosos_se_guardan_tal_cual[Examen <img src=x onerror=alert(1)>]` | Inyección (OWASP A03) | passed | Un título con SQL, HTML o plantillas se guarda como texto literal: ni error 500 ni interpretación. |
| SEC-14 | `test_sec14_textos_maliciosos_se_guardan_tal_cual[Examen ${7*7} {{7*7}}]` | Inyección (OWASP A03) | passed | Un título con SQL, HTML o plantillas se guarda como texto literal: ni error 500 ni interpretación. |
| SEC-15 | `test_sec15_examen_en_el_pasado_se_rechaza` | Validación de entradas | passed | No se crea un examen que empieza en el pasado, ni con duración o tolerancia fuera de rango. |
| SEC-16 | `test_sec16_registro_tiene_limite` | Abuso automatizado | passed | El registro público admite como mucho 20 intentos por minuto desde una misma IP; después responde 429 con Retry-After. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/seguridad/corridas/SECURITY/corrida-03/`. Duración total de la corrida: 17.3 s; código de salida 1._
