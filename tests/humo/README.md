# Pruebas de humo

Producción en modo de solo lectura, después de cada despliegue: los dos dominios, la salud de la API,
cabeceras de seguridad, CORS y que la web cargue.

- **Código:** `test_humo.py`
- **Cómo se corre:** `python tests/evidencia.py SMOKE-PROD --corridas 3` (solo internet)

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [SMOKE-PROD](corridas/SMOKE-PROD/README.md) | 4 | 4 | pasa |

<!-- corridas:fin -->
