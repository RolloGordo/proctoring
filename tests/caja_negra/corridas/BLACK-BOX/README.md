# BLACK-BOX — La API desde fuera: particiones, valores límite, tablas de decisión

- **Qué cubre:** Solo la API por HTTP contra el entorno aislado; sin web, cámara ni audio.
- **Código:** `tests/caja_negra/test_caja_negra.py`
- **Cómo se repite:** `python tests/evidencia.py BLACK-BOX --corridas 3`
- **Requiere:** entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA

## Corridas

| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |
|---|---|---|---|---:|---:|---|---|
| [corrida-01](corrida-01/summary.md) | 2026-12-10 18:14 | `5147e95` | pasa | 105/105 | 43.1 s | sí | — |
| [corrida-02](corrida-02/summary.md) | 2026-12-14 21:10 | `3a59a3a` | falla | 0/1 | 2.7 s | no | La batería recogía toda la carpeta caja_negra/, incluido el archivo nuevo de Playwright (que no se corre en este entorno): falló al reunir los casos y no se ejecutó ninguno. Se corrigió el comando para que corra solo test_caja_negra.py (commit 234714b). |
| [corrida-03](corrida-03/summary.md) | 2026-12-14 21:10 | `3a59a3a` | falla | 0/1 | 1.5 s | no | La batería recogía toda la carpeta caja_negra/, incluido el archivo nuevo de Playwright (que no se corre en este entorno): falló al reunir los casos y no se ejecutó ninguno. Se corrigió el comando para que corra solo test_caja_negra.py (commit 234714b). |
| [corrida-04](corrida-04/summary.md) | 2026-12-14 21:30 | `99c8cb4` | pasa | 105/105 | 44.2 s | sí | — |
| [corrida-05](corrida-05/summary.md) | 2026-12-14 21:31 | `99c8cb4` | pasa | 105/105 | 46.6 s | sí | — |

## Resultado consolidado

Sobre las **3 corridas válidas**: **105 de 105 casos no fallaron en ninguna corrida**.

Ningún caso cambió de resultado entre corridas: la prueba es determinística.

Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, `results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus archivos de la herramienta y `report.md`.

