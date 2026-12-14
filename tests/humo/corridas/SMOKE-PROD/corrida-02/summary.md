# SMOKE-PROD · Producción, solo lectura: dominios, salud, cabeceras

**Tipo:** Humo · **Resultado:** FALLA · **Fecha:** 2026-12-14T21:09:50Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Producción, solo lectura: la web, `/health` de la API, cabeceras y CORS.








## Cómo se reproduce

```bash
python tests/evidencia.py SMOKE-PROD --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --no-project --with pytest --with httpx --with websockets==15.0.1 --with playwright python -m pytest humo -v -p no:cacheprovider -o addopts= --junitxml=humo/corridas/SMOKE-PROD/corrida-02/junit.xml
```

Requiere: acceso a internet (producción, solo lectura).

## Código de la prueba

- `tests/humo/test_humo.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 33 | 29 | 4 | 0 | 0 | 65.06 s |

### Casos que fallan

- `humo.test_humo::test_hu09_supabase_auth`: AssertionError: <!DOCTYPE html>
- `humo.test_humo::test_hu10_supabase_rest_rls`: assert (526 in (200, 401))
- `humo.test_humo::test_hu11_supabase_realtime`: AssertionError: assert 'error' == 'ok'
- `humo.test_humo::test_hu17_instalador_publicado`: AssertionError: assert 'v1.2.0' == 'v1.1.4'

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| HU-01 | `test_hu01_web_responde[proctoring-upao.me-api.proctoring-upao.me]` | Web | passed | Cada dominio sirve la web (200, HTML de la aplicación) en menos de 3 s. |
| HU-01 | `test_hu01_web_responde[proctoring-upao.app-api.proctoring-upao.app]` | Web | passed | Cada dominio sirve la web (200, HTML de la aplicación) en menos de 3 s. |
| HU-01 | `test_hu01_web_responde[web.86-48-18-81.sslip.io-api.86-48-18-81.sslip.io]` | Web | passed | Cada dominio sirve la web (200, HTML de la aplicación) en menos de 3 s. |
| HU-02 | `test_hu02_assets[proctoring-upao.me-api.proctoring-upao.me]` | Web | passed | Los JS y CSS del índice cargan con su tipo MIME correcto y caché larga. |
| HU-02 | `test_hu02_assets[proctoring-upao.app-api.proctoring-upao.app]` | Web | passed | Los JS y CSS del índice cargan con su tipo MIME correcto y caché larga. |
| HU-03 | `test_hu03_ruta_spa[proctoring-upao.me-api.proctoring-upao.me]` | Web | passed | Una ruta interna (/login) devuelve la aplicación, y un archivo oculto (/.env) devuelve 404. |
| HU-03 | `test_hu03_ruta_spa[proctoring-upao.app-api.proctoring-upao.app]` | Web | passed | Una ruta interna (/login) devuelve la aplicación, y un archivo oculto (/.env) devuelve 404. |
| HU-04 | `test_hu04_api_salud[proctoring-upao.me-api.proctoring-upao.me]` | API | passed | /health responde ok, en producción y con la autenticación activada. |
| HU-04 | `test_hu04_api_salud[proctoring-upao.app-api.proctoring-upao.app]` | API | passed | /health responde ok, en producción y con la autenticación activada. |
| HU-04 | `test_hu04_api_salud[web.86-48-18-81.sslip.io-api.86-48-18-81.sslip.io]` | API | passed | /health responde ok, en producción y con la autenticación activada. |
| HU-05 | `test_hu05_cors[proctoring-upao.me-api.proctoring-upao.me]` | API | passed | El preflight de CORS autoriza a la web de su dominio. |
| HU-05 | `test_hu05_cors[proctoring-upao.app-api.proctoring-upao.app]` | API | passed | El preflight de CORS autoriza a la web de su dominio. |
| HU-05 | `test_hu05_cors[web.86-48-18-81.sslip.io-api.86-48-18-81.sslip.io]` | API | passed | El preflight de CORS autoriza a la web de su dominio. |
| HU-06 | `test_hu06_protegido_sin_token[proctoring-upao.me-api.proctoring-upao.me]` | API | passed | Un endpoint protegido sin token responde 401 (la autenticación está puesta). |
| HU-06 | `test_hu06_protegido_sin_token[proctoring-upao.app-api.proctoring-upao.app]` | API | passed | Un endpoint protegido sin token responde 401 (la autenticación está puesta). |
| HU-07 | `test_hu07_certificado[proctoring-upao.me]` | TLS | passed | El certificado es válido para el dominio y le quedan más de 14 días. |
| HU-07 | `test_hu07_certificado[api.proctoring-upao.me]` | TLS | passed | El certificado es válido para el dominio y le quedan más de 14 días. |
| HU-07 | `test_hu07_certificado[proctoring-upao.app]` | TLS | passed | El certificado es válido para el dominio y le quedan más de 14 días. |
| HU-07 | `test_hu07_certificado[api.proctoring-upao.app]` | TLS | passed | El certificado es válido para el dominio y le quedan más de 14 días. |
| HU-07 | `test_hu07_certificado[web.86-48-18-81.sslip.io]` | TLS | passed | El certificado es válido para el dominio y le quedan más de 14 días. |
| HU-07 | `test_hu07_certificado[api.86-48-18-81.sslip.io]` | TLS | passed | El certificado es válido para el dominio y le quedan más de 14 días. |
| HU-08 | `test_hu08_http_a_https_y_hsts[proctoring-upao.me-api.proctoring-upao.me]` | TLS | passed | HTTP redirige a HTTPS y la respuesta trae HSTS de un año y nosniff. |
| HU-08 | `test_hu08_http_a_https_y_hsts[proctoring-upao.app-api.proctoring-upao.app]` | TLS | passed | HTTP redirige a HTTPS y la respuesta trae HSTS de un año y nosniff. |
| HU-09 | `test_hu09_supabase_auth` | Supabase | failed | Auth responde (el proyecto no está pausado). |
| HU-10 | `test_hu10_supabase_rest_rls` | Supabase | failed | La base responde y, sin sesión, RLS no deja leer ningún evento. |
| HU-11 | `test_hu11_supabase_realtime` | Supabase | failed | Realtime acepta una conexión WebSocket y la unión a un canal. |
| HU-12 | `test_hu12_replicas` | Servidor | passed | Todos los servicios de Swarm tienen corriendo las réplicas que piden. |
| HU-13 | `test_hu13_autoescalador` | Servidor | passed | El autoescalador está activo, habilitado al arranque y midiendo (última medición de hace menos de 1 min). |
| HU-14 | `test_hu14_worker_ia_y_redis` | Servidor | passed | Cada worker de IA responde su salud, que incluye la conexión a Redis (503 si la pierde). |
| HU-15 | `test_hu15_recursos` | Servidor | passed | El disco tiene más de 20 % libre y la memoria disponible pasa de 2 GB. |
| HU-16 | `test_hu16_puertos_cerrados` | Red | passed | Desde fuera, el panel de Dokploy (3000), Redis (6379) y la API directa (8000) no responden. |
| HU-17 | `test_hu17_instalador_publicado` | Distribución | failed | La última versión publicada de la app de escritorio es la 1.1.4 y su instalador se puede descargar. |
| HU-18 | `test_hu18_navegador_real` | Navegador | passed | Chrome abre el login de proctoring-upao.me sin errores de consola, con crossOriginIsolated (lo exige el detector de voz) y la API de su dominio. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`pantallas`](pantallas)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/humo/corridas/SMOKE-PROD/corrida-02/`. Duración total de la corrida: 67.9 s; código de salida 1._
