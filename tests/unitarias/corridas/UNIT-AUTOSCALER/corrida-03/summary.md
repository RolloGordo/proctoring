# UNIT-AUTOSCALER · Autoescalador del VPS

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-14T21:05:33Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** El autoescalador aislado, con Docker simulado.

















## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-AUTOSCALER --corridas 1
```

Comando ejecutado en `deploy/autoescalado/`:

```bash
uv run -q --no-project --with pytest python -m pytest -v -p no:cacheprovider --junitxml=../../tests/unitarias/corridas/UNIT-AUTOSCALER/corrida-03/junit.xml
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

_Generado por `tests/evidencia.py` en `tests/unitarias/corridas/UNIT-AUTOSCALER/corrida-03/`. Duración total de la corrida: 1.2 s; código de salida 0._
