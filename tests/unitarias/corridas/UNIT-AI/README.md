# UNIT-AI — Servicio de IA: transcripción, worker de audio, verificación facial (con dobles)

- **Qué cubre:** Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos.
- **Código:** `services/ai/tests`
- **Cómo se repite:** `python tests/evidencia.py UNIT-AI --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 01:09 | `b5bf2db` | pasa | 229/235 | 11.3 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:04 | `3a59a3a` | pasa | 229/235 | 15.1 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:05 | `3a59a3a` | pasa | 229/235 | 11.2 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **229 de 235 casos no fallaron en ninguna corrida** (6 omitidos a propósito).

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

