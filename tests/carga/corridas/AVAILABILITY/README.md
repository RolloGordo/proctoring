# AVAILABILITY — MTTR con caídas provocadas (una réplica, todas, Redis) y MTBF observado en producción

- **Qué cubre:** Réplicas de la API y Redis del entorno aislado (caídas provocadas) y el historial de producción.
- **Código:** `tests/carga/disponibilidad.py`
- **Cómo se repite:** `python tests/evidencia.py AVAILABILITY --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA; sudo sin contraseña para matar procesos; lectura de Docker Swarm de producción

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/report.md) | 2026-12-10 18:24 | `8d19000` | medición completa (metas en report.md) | — | 216.8 s | sí | — |
| [corrida-02](corrida-02/report.md) | 2026-12-14 21:28 | `3a59a3a` | medición completa (metas en report.md) | — | 713.6 s | sí | — |

## Resultado consolidado

2 corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la última válida (corrida-02).

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

