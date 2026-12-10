# UNIT-AI · Servicio de IA: transcripción, worker de audio, verificación facial (con dobles)

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-10T17:45:00Z · **Commit:** `1ca3f61` (`feat/EN-037-registro-y-validaciones`)

## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-AI
```

Comando ejecutado en `services/ai/`:

```bash
uv run pytest -v -p no:cacheprovider --junitxml=../../docs/evidence/UNIT-AI/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `services/ai/tests`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 232 | 226 | 0 | 0 | 6 | 4.81 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-AI/`. Duración total de la corrida: 11.1 s; código de salida 0._
