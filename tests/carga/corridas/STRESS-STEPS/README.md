# STRESS-STEPS — Carga escalonada 1→5→10→30→50→100→300 estudiantes con todos los servicios (cámara, audio, transcripción)

- **Qué cubre:** Un examen real con todos los servicios a la vez: HTTP de la API, verificación de rostro, capturas a Storage y voz con transcripción y similitud en el worker de IA.
- **Código:** `tests/carga/escalones.py`, `tests/carga/locustfile.py`, `tests/carga/completa/ia_audio.py`
- **Cómo se repite:** `python tests/evidencia.py STRESS-STEPS --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-11 00:51 | `543fad1` | medición completa (metas en report.md) | — | 3250.5 s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-14 23:17 | `e3da247` | medición completa (metas en report.md) | — | 3062.8 s | sí | — |

## Resultado consolidado

2 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-02).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

