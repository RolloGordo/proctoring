# E2E-WEB — Docente y estudiante en navegadores reales

- **Qué cubre:** La web en Chromium real (docente y estudiante) contra el entorno aislado; sin la app de escritorio ni cámara física.
- **Código:** `tests/e2e/test_e2e_web.py`
- **Cómo se repite:** `python tests/evidencia.py E2E-WEB --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA y la web de carga (tests/carga/video/web-local.sh)

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 18:18 | `5147e95` | pasa | 15/15 | 71.3 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:16 | `3a59a3a` | falla | 0/15 | 12.9 s | no | No se ejecutó ningún caso: «--with playwright» trajo una versión nueva de Playwright cuyo Chromium no estaba instalado en el VPS. Se instaló (playwright install chromium) y se repitió. |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:16 | `3a59a3a` | falla | 0/15 | 7.9 s | no | No se ejecutó ningún caso: «--with playwright» trajo una versión nueva de Playwright cuyo Chromium no estaba instalado en el VPS. Se instaló (playwright install chromium) y se repitió. |
| [corrida-04](corrida-04/summary.md) | 2026-12-14 21:32 | `99c8cb4` | falla | 13/15 | 40.4 s | no | Error de la prueba, no del sistema: tras cambiar el texto del contador (commit 6a2cd39), el patrón «^2 preguntas» coincidía con los dos contadores de la pantalla y Playwright no eligió ninguno; E2E-03b falló en cascada. La captura muestra las 2 preguntas guardadas. Se corrigió el selector (commit siguiente). |
| [corrida-05](corrida-05/summary.md) | 2026-12-14 21:33 | `99c8cb4` | falla | 13/15 | 59.4 s | no | Error de la prueba, no del sistema: tras cambiar el texto del contador (commit 6a2cd39), el patrón «^2 preguntas» coincidía con los dos contadores de la pantalla y Playwright no eligió ninguno; E2E-03b falló en cascada. La captura muestra las 2 preguntas guardadas. Se corrigió el selector (commit siguiente). |
| [corrida-06](corrida-06/summary.md) | 2026-12-14 21:35 | `3fad7b6` | pasa | 15/15 | 41.1 s | sí | — |
| [corrida-07](corrida-07/summary.md) | 2026-12-14 21:36 | `3fad7b6` | pasa | 15/15 | 62.7 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **15 de 15 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

