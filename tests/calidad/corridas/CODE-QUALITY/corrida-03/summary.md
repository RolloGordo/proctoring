# CODE-QUALITY · Cobertura del dominio, complejidad ciclomática y mutación de la API

**Tipo:** Calidad del código · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-14T21:08:42Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** El código de la API: toda su suite para la cobertura del dominio y el análisis estático para la complejidad.

















## Cómo se reproduce

```bash
python tests/evidencia.py CODE-QUALITY --corridas 1
```

Comando ejecutado en `tests/calidad/`:

```bash
python metricas_codigo.py --salida corridas/CODE-QUALITY/corrida-03
```

Requiere: ninguno.

## Código de la prueba

- `tests/calidad/metricas_codigo.py`

## Archivos de esta evidencia

- [`coverage-domain.json`](coverage-domain.json)
- [`coverage-output.txt`](coverage-output.txt)
- [`mutmut.json`](mutmut.json)
- [`output.txt`](output.txt)
- [`radon-cc.json`](radon-cc.json)
- [`report.md`](report.md)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/calidad/corridas/CODE-QUALITY/corrida-03/`. Duración total de la corrida: 89.5 s; código de salida 0._
