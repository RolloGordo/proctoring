# REALTIME — Alertas en vivo por Supabase Realtime con 300 y 600 estudiantes haciendo trampa a la vez

- **Qué cubre:** WebSocket de Supabase Realtime y la API: los estudiantes mandan señales por HTTP y el docente las recibe en vivo. Sin cámara ni audio: las señales son las que mandaría el cliente.
- **Código:** `tests/carga/completa/tiempo_real.py`
- **Cómo se obtuvo:** `uv run python completa/tiempo_real.py (paso realtime-N)`


## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo si no vale |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-11-18 00:00 | `c5861ba` | medición completa (meta: alerta al docente < 5 s) | — | — s | sí | — |

## Resultado consolidado

1 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-01).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

