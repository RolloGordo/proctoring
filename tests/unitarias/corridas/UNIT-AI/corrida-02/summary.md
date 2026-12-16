# UNIT-AI · Servicio de IA: transcripción, worker de audio, verificación facial (con dobles)

**Tipo:** Unitarias · **Resultado:** PASA · **Fecha:** 2026-12-14T21:04:57Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos.

















## Cómo se reproduce

```bash
python tests/evidencia.py UNIT-AI --corridas 1
```

Comando ejecutado en `services/ai/`:

```bash
uv run pytest -v -p no:cacheprovider --junitxml=../../tests/unitarias/corridas/UNIT-AI/corrida-02/junit.xml
```

Requiere: ninguno.

## Código de la prueba

- `services/ai/tests`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 235 | 229 | 0 | 0 | 6 | 5.37 s |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/unitarias/corridas/UNIT-AI/corrida-02/`. Duración total de la corrida: 15.1 s; código de salida 0._
