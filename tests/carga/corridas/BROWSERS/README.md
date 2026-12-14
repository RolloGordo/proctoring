# BROWSERS — 8 navegadores Chromium reales rindiendo con la supervisión encendida

- **Qué cubre:** La web real del examen en Chromium con la supervisión encendida: cámara (video de prueba de Chromium), micrófono (un WAV), detectores de MediaPipe en el navegador, envío de señales y la vista en vivo del docente. Sin la app de escritorio.
- **Código:** `tests/carga/video/carga_video.py`
- **Cómo se obtuvo:** `uv run python video/carga_video.py (paso navegadores)`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-11-18 00:00 | `c5861ba` | medición completa; defecto encontrado (corregido en #120) | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

