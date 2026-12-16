# UNIT-DESKTOP · App de escritorio: kiosco, pantallas, procesos, protocolo

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-14T21:05:30Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Proceso principal de la app de escritorio aislado (vitest); sin Electron ni API.

















## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-DESKTOP --corridas 1
```

Comando ejecutado en `apps/desktop/`:

```bash
npx vitest run --reporter=default --reporter=junit --outputFile.junit=../../tests/unitarias/corridas/UNIT-DESKTOP/corrida-03/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `apps/desktop/src`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 65 | 65 | 0 | 0 | 0 | 0.28 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/unitarias/corridas/UNIT-DESKTOP/corrida-03/`. Duración total de la corrida: 2.2 s; código de salida 0._
