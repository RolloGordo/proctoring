# UNIT-WEB · Web (docente y examen): lógica y componentes

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-14T21:05:17Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Lógica y componentes de la web aislados (vitest); sin navegador real ni API.

















## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-WEB --corridas 1
```

Comando ejecutado en `apps/web/`:

```bash
npx vitest run --reporter=default --reporter=junit --outputFile.junit=../../tests/unitarias/corridas/UNIT-WEB/corrida-02/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `apps/web/src`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 390 | 390 | 0 | 0 | 0 | 7.09 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/unitarias/corridas/UNIT-WEB/corrida-02/`. Duración total de la corrida: 8.2 s; código de salida 0._
