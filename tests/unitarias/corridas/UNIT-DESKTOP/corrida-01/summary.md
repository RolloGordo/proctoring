# UNIT-DESKTOP · App de escritorio: kiosco, pantallas, procesos, protocolo

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-11T04:08:42Z · **Commit:** `58e0379` (`feat/EN-038-hallazgos-agentes`)

**Qué cubre:** Proceso principal de la app de escritorio aislado (vitest); sin Electron ni API.
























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
| 65 | 65 | 0 | 0 | 0 | 0.3 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-DESKTOP/`. Duración total de la corrida: 3.4 s; código de salida 0._
