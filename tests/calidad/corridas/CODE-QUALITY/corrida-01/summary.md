# CODE-QUALITY — Cobertura del dominio, complejidad ciclomática y mutación de la API

- **Fecha:** 2026-12-11T22:02:33+00:00 · commit `f1e45a3`

**Qué cubre:** El código de la API: toda su suite para la cobertura del dominio y el análisis estático para la complejidad.

















- **Qué cubre:** el código de la API (services/api): toda su suite para la cobertura del dominio y el análisis estático para la complejidad.
- **Código:** tests/calidad/metricas_codigo.py
- **Comando:** `python tests/calidad/metricas_codigo.py pruebas-out/mutmut.json`

## Resultados

| Métrica | Valor | Meta | Evaluación |
|---|---:|---|---|
| Cobertura de líneas del dominio | 96 % | ≥ 80 % | Cumple |
| Ramas del dominio cubiertas | 331 de 358 | — | — |
| Complejidad ciclomática media (820 funciones) | 2.78 (rango A) | rango A | Cumple |
| Puntaje de mutación del dominio (mutmut, corrida del 27/11) | 97.9 % (229/234) | ≥ 90 % | Cumple |

La mutación se corrió el 27/11/2026 (mutmut 3.3.1, horas de cómputo); `mutmut.json` explica cada mutante que sobrevive.

## Funciones más complejas

| Función | Complejidad | Rango |
|---|---:|---|
| `_parse_item` | 80 | F |
| `parse_manifest` | 24 | D |
| `ExamSession.with_changes` | 24 | D |
| `ExamSession.create` | 23 | D |
| `_build_options` | 21 | D |

## Archivos

- `coverage-domain.json`
- `coverage-output.txt`
- `mutmut.json`
- `radon-cc.json`
- `run.json`
