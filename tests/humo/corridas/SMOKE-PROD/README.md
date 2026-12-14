# SMOKE-PROD — Producción, solo lectura: dominios, salud, cabeceras

- **Qué cubre:** Producción, solo lectura: la web, `/health` de la API, cabeceras y CORS.
- **Código:** `tests/humo/test_humo.py`
- **Cómo se repite:** `python tests/evidencia.py SMOKE-PROD --corridas 3`
- **Requiere:** acceso a internet (producción, solo lectura)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 23:49 | `bd1aedb` | pasa | 33/33 | 67.8 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:09 | `3a59a3a` | falla | 29/33 | 67.9 s | sí | Supabase respondió 526 (falla de certificado en su borde de Cloudflare) a auth, REST y Realtime durante la corrida: incidente externo, que la prueba de humo detectó como debe. A las 21:24 UTC ya respondía normal. HU-17 falló porque la prueba esperaba la versión 1.1.4 escrita a mano y ya se había publicado la 1.2.0; ahora lee la versión de apps/desktop/package.json. |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:10 | `3a59a3a` | falla | 30/33 | 50.6 s | sí | Supabase respondió 526 (falla de certificado en su borde de Cloudflare) a auth y REST durante la corrida: incidente externo, que la prueba de humo detectó como debe. A las 21:24 UTC ya respondía normal. HU-17 falló porque la prueba esperaba la versión 1.1.4 escrita a mano y ya se había publicado la 1.2.0; ahora lee la versión de apps/desktop/package.json. |
| [corrida-04](corrida-04/summary.md) | 2026-12-14 21:25 | `3a59a3a` | pasa | 33/33 | 51.0 s | sí | — |

## Resultado consolidado

Sobre las **4 corridas válidas**: **29 de 33 casos no fallaron en ninguna corrida**.

Resultado distinto entre corridas (inestables):

- `humo.test_humo::test_hu09_supabase_auth`: corrida-01 pasa, corrida-02 falla, corrida-03 falla, corrida-04 pasa
- `humo.test_humo::test_hu10_supabase_rest_rls`: corrida-01 pasa, corrida-02 falla, corrida-03 falla, corrida-04 pasa
- `humo.test_humo::test_hu11_supabase_realtime`: corrida-01 pasa, corrida-02 falla, corrida-03 pasa, corrida-04 pasa
- `humo.test_humo::test_hu17_instalador_publicado`: corrida-01 pasa, corrida-02 falla, corrida-03 falla, corrida-04 pasa

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

