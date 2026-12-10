# UNIT-WEB · Web (docente y examen): lógica y componentes

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-10T17:45:09Z · **Commit:** `1ca3f61` (`feat/EN-037-registro-y-validaciones`)

## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-WEB
```

Comando ejecutado en `apps/web/`:

```bash
npx vitest run --reporter=default --reporter=junit --outputFile.junit=../../docs/evidence/UNIT-WEB/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `apps/web/src`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 386 | 386 | 0 | 0 | 0 | 6.96 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-WEB/`. Duración total de la corrida: 8.4 s; código de salida 0._
