# Pruebas de seguridad

Permisos de los clientes en la base (grants y RLS vistos desde PostgREST), tokens falsificados, límite de
peticiones, registro público, inyección y validación de entradas. Los casos SEC-xx también vuelven a
comprobar los hallazgos de las pruebas con agentes.

- **Código:** `test_seguridad.py`
- **Cómo se corre:** `python tests/evidencia.py SECURITY --corridas 3` (entorno aislado)

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [SECURITY](corridas/SECURITY/README.md) | 6 | 4 | pasa |

<!-- corridas:fin -->
