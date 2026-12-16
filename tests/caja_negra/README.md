# Pruebas de caja negra

El sistema visto desde fuera, sin mirar su código: particiones de equivalencia, valores límite y tablas de
decisión. Dos baterías:

| Batería | Por dónde entra | Herramienta | Código |
|---|---|---|---|
| BLACK-BOX-WEB | **La interfaz**: escribe en los formularios como una persona y guarda una captura de cada mensaje | Playwright (Chromium) | `test_caja_negra_web.py` |
| BLACK-BOX | La API por HTTP | pytest + httpx | `test_caja_negra.py` |

```bash
python tests/evidencia.py BLACK-BOX-WEB --corridas 3   # levanta la web y una API en memoria; no toca producción
python tests/evidencia.py BLACK-BOX --corridas 3       # necesita el entorno aislado (tests/carga/README.md)
```

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [BLACK-BOX](corridas/BLACK-BOX/README.md) | 5 | 3 | pasa |
| [BLACK-BOX-WEB](corridas/BLACK-BOX-WEB/README.md) | 3 | 3 | pasa |

<!-- corridas:fin -->
