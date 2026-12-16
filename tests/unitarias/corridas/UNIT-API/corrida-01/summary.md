# UNIT-API · API principal: dominio, casos de uso y endpoints con adaptadores en memoria

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-11T04:08:28Z · **Commit:** `58e0379` (`feat/EN-038-hallazgos-agentes`)

**Qué cubre:** Código de la API aislado, con adaptadores en memoria; sin red ni servicios externos.
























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
| 1189 | 1182 | 0 | 0 | 7 | 41.07 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/UNIT-API/`. Duración total de la corrida: 51.1 s; código de salida 0._
