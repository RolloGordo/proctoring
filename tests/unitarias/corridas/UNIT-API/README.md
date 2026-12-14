# UNIT-API — API principal: dominio, casos de uso y endpoints con adaptadores en memoria

- **Qué cubre:** Código de la API aislado, con adaptadores en memoria; sin red ni servicios externos.
- **Código:** `services/api/tests/unit`, `services/api/tests/integration`
- **Cómo se repite:** `python tests/evidencia.py UNIT-API --corridas 3`
- **Requiere:** ninguno

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-11 04:08 | `58e0379` | pasa | 1182/1189 | 51.1 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:04 | `3a59a3a` | pasa | 1182/1189 | 48.0 s | sí | — |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:04 | `3a59a3a` | pasa | 1182/1189 | 42.1 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **1200 de 1207 casos no fallaron en ninguna corrida** (7 omitidos a propósito); 18 casos se agregaron después de la primera corrida y solo están en las siguientes.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

