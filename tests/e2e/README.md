# Pruebas extremo a extremo

El docente y el estudiante en navegadores reales (Playwright con Chromium): crear el examen, entrar con el
código, verificar la identidad, rendir, supervisar, entregar, calificar y decidir. Guarda capturas.

- **Código:** `test_e2e_web.py` (web) y `escritorio.mjs` (app Electron)
- **Cómo se corre:** `python tests/evidencia.py E2E-WEB --corridas 3` (entorno aislado y la web de carga)

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [E2E-WEB](corridas/E2E-WEB/README.md) | 1 | 1 | pasa |

<!-- corridas:fin -->
