# INTEGRATION · Fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime

**Tipo:** Integración · **Resultado:** PASA · **Fecha:** 2026-12-14T21:14:33Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Todos los servicios reales del entorno aislado: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA (transcripción, similitud y rostro) y Realtime; un estudiante a la vez.


















## Cómo se reproduce

```bash
python tests/evidencia.py INTEGRATION --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with websockets==15.0.1 python -m pytest integracion -v -p no:cacheprovider -o addopts= --junitxml=integracion/corridas/INTEGRATION/corrida-02/junit.xml
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/integracion/test_integracion.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 18 | 18 | 0 | 0 | 0 | 73.92 s |

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| IN-01 | `test_in01_token_real_de_auth` | Supabase Auth ⇄ API | passed | Un token emitido por Auth al iniciar sesión con contraseña (no uno firmado por la prueba) es aceptado por la API, que lo verifica con el JWKS de Auth. |
| IN-02 | `test_in02_rol_desde_profiles` | API ⇄ PostgreSQL | passed | El rol que aplica la API sale de la tabla profiles: un perfil teacher entra al panel y uno student recibe 403. |
| IN-03 | `test_in03_evento_persistido` | API ⇄ PostgreSQL | passed | Un evento aceptado por la API queda en events con los mismos campos, y su alerta en alerts ligada por event_id. |
| IN-04 | `test_in04_riesgo_persistido` | API ⇄ PostgreSQL | passed | El riesgo queda en risk_scores desglosado por señal, y coincide con lo que la API le muestra al docente. |
| IN-05 | `test_in05_preguntas_sin_clave_desde_la_base` | API ⇄ PostgreSQL | passed | La base guarda la respuesta correcta, pero la API se la quita al estudiante al servir las preguntas. |
| IN-06 | `test_in06_rls_estudiante_no_lee_ajenos` | Cliente ⇄ PostgreSQL (RLS) | passed | Con su token real y la clave publicable, un estudiante que consulta la base directamente no ve los eventos, alertas ni perfiles de otro. |
| IN-07 | `test_in07_rls_estudiante_no_inserta_eventos` | Cliente ⇄ PostgreSQL (RLS) | passed | Un estudiante no puede saltarse la API insertando un evento directo en la base (la API es la que valida módulos, límite de peticiones y crea la alerta). |
| IN-07b | `test_in07b_rls_estudiante_no_escala_rol` | Cliente ⇄ PostgreSQL (RLS) | passed | Un estudiante no puede subirse el rol a teacher ni borrar alertas escribiendo directo en la base. |
| IN-08 | `test_in08_caras_de_referencia_solo_servidor` | Cliente ⇄ PostgreSQL (RLS) | passed | Las fotos de referencia (reference_faces) no se leen desde el cliente, ni siquiera las propias. |
| IN-09 | `test_in09_subida_firmada_y_bucket_privado` | API ⇄ Storage | passed | La API firma una subida; el cliente sube directo a Storage; el objeto existe, no se lee sin firma y el docente lo abre con una URL firmada de lectura. |
| IN-10 | `test_in10_estudiante_no_firma_rutas_ajenas` | API ⇄ Storage | passed | Un estudiante no puede pedir una URL de subida a nombre de otro estudiante. |
| IN-11 | `test_in11_audio_por_la_cola_hasta_el_analisis` | API ⇄ Redis ⇄ worker IA ⇄ API | passed | Un speech_detected con su audio se encola, el worker lo transcribe con Whisper y lo compara con el enunciado, y el resultado vuelve a audio_analyses. |
| IN-12 | `test_in12_cola_sobrevive_a_un_worker` | Redis ⇄ workers | passed | Con varios audios a la vez, la cola los reparte entre los dos workers y todos terminan analizados. |
| IN-13 | `test_in13_endpoint_interno_exige_secreto` | worker IA ⇄ API | passed | Los endpoints internos que usa el worker rechazan a quien no trae el secreto compartido, aunque sea un docente con token válido. |
| IN-14 | `test_in14_alerta_llega_por_realtime` | PostgreSQL ⇄ Realtime ⇄ cliente | passed | El docente suscrito por WebSocket recibe la alerta en menos de 5 s desde que el estudiante manda la señal (SPEC-009 CA-2). |
| IN-15 | `test_in15_realtime_no_filtra_a_otro_docente` | Realtime (RLS) | passed | Otro docente suscrito al mismo examen no recibe sus alertas: Realtime respeta las políticas de la tabla. |
| IN-16 | `test_in16_limite_compartido_entre_replicas` | réplicas de la API ⇄ Redis | passed | El límite de 10 intentos de código por minuto se cuenta en Redis: aunque nginx reparta entre las 2 réplicas, el 11.º intento es 429. |
| IN-17 | `test_in17_preguntas_por_el_balanceador` | nginx ⇄ réplicas | passed | 40 lecturas seguidas por el balanceador responden todas 200 y con los mismos datos, venga de la réplica que venga. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/integracion/corridas/INTEGRATION/corrida-02/`. Duración total de la corrida: 75.1 s; código de salida 0._
