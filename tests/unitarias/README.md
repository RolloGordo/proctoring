# Pruebas unitarias

Cada componente aislado, con dobles en lugar de la red, la base o los modelos. El código vive en la suite de
cada servicio; aquí se guardan sus corridas para leer todas las pruebas en un solo sitio.

| Componente | Herramienta | Código |
|---|---|---|
| API principal (dominio, casos de uso, endpoints con `TestClient`) | pytest | `services/api/tests/` |
| Servicio de IA (transcripción, worker de audio, rostro) | pytest | `services/ai/tests/` |
| Web del docente y del examen | vitest | `apps/web/src/**/*.test.ts` |
| App de escritorio (proceso principal) | vitest | `apps/desktop/src/main/*.test.ts` |
| Autoescalador del VPS | pytest | `deploy/autoescalado/test_autoescalador.py` |

```bash
python tests/evidencia.py UNIT-API UNIT-AI UNIT-WEB UNIT-DESKTOP UNIT-AUTOSCALER --corridas 3
```

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [UNIT-API](corridas/UNIT-API/README.md) | 1 | 1 | pasa |
| [UNIT-AI](corridas/UNIT-AI/README.md) | 1 | 1 | pasa |
| [UNIT-WEB](corridas/UNIT-WEB/README.md) | 1 | 1 | pasa |
| [UNIT-DESKTOP](corridas/UNIT-DESKTOP/README.md) | 1 | 1 | pasa |
| [UNIT-AUTOSCALER](corridas/UNIT-AUTOSCALER/README.md) | 1 | 1 | pasa |

<!-- corridas:fin -->
