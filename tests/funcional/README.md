# Pruebas funcionales

Cada funcionalidad contra su requisito (historias de usuario y SPEC), por la API del entorno aislado. La
matriz de escenarios, casos y ejecución está en el Excel de la prueba funcional; estas corridas son su
ejecución automatizada.

- **Código:** `test_funcional.py`
- **Cómo se corre:** `python tests/evidencia.py FUNCTIONAL --corridas 3` (entorno aislado)

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [FUNCTIONAL](corridas/FUNCTIONAL/README.md) | 3 | 3 | pasa |

<!-- corridas:fin -->
