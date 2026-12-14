# Pruebas de integración

Las fronteras reales entre componentes: Auth, PostgreSQL con RLS, Storage, Redis, los workers de IA
(transcripción, similitud y rostro) y Realtime, todos del entorno aislado.

- **Código:** `test_integracion.py`
- **Cómo se corre:** `python tests/evidencia.py INTEGRATION --corridas 3` (entorno aislado)

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [INTEGRATION](corridas/INTEGRATION/README.md) | 3 | 3 | pasa |

<!-- corridas:fin -->
