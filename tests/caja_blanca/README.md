# Pruebas de caja blanca

Caminos básicos (McCabe) de las reglas críticas del dominio —calificación, riesgo, sorteo de preguntas— y
del limitador de peticiones, con cobertura de ramas (pytest-cov). Cada caso lleva en su docstring
`ID | técnica | resultado esperado`.

- **Código:** `test_caja_blanca.py`
- **Herramienta:** pytest + pytest-cov (cobertura de ramas)
- **Cómo se corre:** `python tests/evidencia.py WHITE-BOX --corridas 3` (no necesita servicios)

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [WHITE-BOX](corridas/WHITE-BOX/README.md) | 3 | 3 | pasa |

<!-- corridas:fin -->
