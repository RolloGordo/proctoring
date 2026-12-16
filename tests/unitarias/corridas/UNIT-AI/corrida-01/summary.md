# UNIT-AI · Servicio de IA: transcripción, worker de audio, verificación facial (con dobles)

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-11T01:09:26Z · **Commit:** `b5bf2db` (`feat/EN-037-registro-y-validaciones`)

**Qué cubre:** Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos.
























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
| 235 | 229 | 0 | 0 | 6 | 4.82 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-AI/`. Duración total de la corrida: 11.3 s; código de salida 0._
