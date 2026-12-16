# UNIT-API · API principal: dominio, casos de uso y endpoints con adaptadores en memoria

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-14T21:04:42Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Código de la API aislado, con adaptadores en memoria; sin red ni servicios externos.

















## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-API --corridas 1
```

Comando ejecutado en `services/api/`:

```bash
uv run pytest -v -p no:cacheprovider --junitxml=../../tests/unitarias/corridas/UNIT-API/corrida-03/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `services/api/tests/unit`
- `services/api/tests/integration`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 1189 | 1182 | 0 | 0 | 7 | 33.13 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/unitarias/corridas/UNIT-API/corrida-03/`. Duración total de la corrida: 42.1 s; código de salida 0._
