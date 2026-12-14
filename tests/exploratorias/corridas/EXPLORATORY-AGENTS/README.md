# EXPLORATORY-AGENTS — Tres agentes autónomos (docente, tramposo, atacante)

- **Qué cubre:** La web, la API y PostgREST del entorno aislado, usados por tres agentes como los usaría una persona (Chrome real y peticiones directas); sin la app de escritorio.
- **Código:** `—`
- **Cómo se obtuvo:** `python tests/evidencias/importar_previas.py pruebas-out/ev  (corrida original: carpetas de trabajo de los tres agentes, fuera del repositorio (sus capturas y escenarios.json están en esta carpeta); tests/evidencias/ev_agentes_repro.py (reproducción); tests/informes/agentes.py.)`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-02 00:00 | `2d424f5` | 22 corregidos, 2 mitigados, 0 sin corregir (de 24) | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

