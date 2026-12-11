# UNIT-API · API principal: dominio, casos de uso y endpoints con adaptadores en memoria

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-10T23:47:19Z · **Commit:** `bd1aedb` (`feat/EN-037-registro-y-validaciones`)

## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-API
```

Comando ejecutado en `services/api/`:

```bash
uv run pytest -v -p no:cacheprovider --junitxml=../../docs/evidence/UNIT-API/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `services/api/tests/unit`
- `services/api/tests/integration`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 1144 | 1137 | 0 | 0 | 7 | 34.46 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-API/`. Duración total de la corrida: 48.6 s; código de salida 0._
