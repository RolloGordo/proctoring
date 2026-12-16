# BLACK-BOX · La API desde fuera: particiones, valores límite, tablas de decisión

**Tipo:** Caja negra · **Resultado:** FALLA · **Fecha:** 2026-12-14T21:10:58Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Solo la API por HTTP contra el entorno aislado; sin web, cámara ni audio.


















## Cómo se reproduce

```bash
python tests/evidencia.py BLACK-BOX --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with websockets==15.0.1 python -m pytest caja_negra -v -p no:cacheprovider -o addopts= --junitxml=caja_negra/corridas/BLACK-BOX/corrida-03/junit.xml
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/caja_negra/test_caja_negra.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 1 | 0 | 0.0 s |

### Casos que fallan

- `::caja_negra.test_caja_negra_web`: collection failure

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/caja_negra/corridas/BLACK-BOX/corrida-03/`. Duración total de la corrida: 1.5 s; código de salida 2._
