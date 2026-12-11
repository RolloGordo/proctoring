# UNIT-DESKTOP · App de escritorio: kiosco, pantallas, procesos, protocolo

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-10T23:47:53Z · **Commit:** `bd1aedb` (`feat/EN-037-registro-y-validaciones`)

## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-DESKTOP
```

Comando ejecutado en `apps/desktop/`:

```bash
npx vitest run --reporter=default --reporter=junit --outputFile.junit=../../docs/evidence/UNIT-DESKTOP/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `apps/desktop/src`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 59 | 59 | 0 | 0 | 0 | 0.27 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-DESKTOP/`. Duración total de la corrida: 3.8 s; código de salida 0._
