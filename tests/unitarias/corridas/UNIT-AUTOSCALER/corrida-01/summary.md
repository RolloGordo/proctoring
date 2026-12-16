# UNIT-AUTOSCALER · Autoescalador del VPS

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-10T23:47:56Z · **Commit:** `bd1aedb` (`feat/EN-037-registro-y-validaciones`)

**Qué cubre:** El autoescalador aislado, con Docker simulado.
























## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-AUTOSCALER
```

Comando ejecutado en `deploy/autoescalado/`:

```bash
uv run -q --no-project --with pytest python -m pytest -v -p no:cacheprovider --junitxml=../../docs/evidence/UNIT-AUTOSCALER/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `deploy/autoescalado/test_autoescalador.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 7 | 7 | 0 | 0 | 0 | 0.0 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-AUTOSCALER/`. Duración total de la corrida: 2.4 s; código de salida 0._
