# UNIT-WEB · Web (docente y examen): lógica y componentes

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-11T04:08:38Z · **Commit:** `58e0379` (`feat/EN-038-hallazgos-agentes`)

**Qué cubre:** Lógica y componentes de la web aislados (vitest); sin navegador real ni API.
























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
| 390 | 390 | 0 | 0 | 0 | 7.22 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-WEB/`. Duración total de la corrida: 10.0 s; código de salida 0._
