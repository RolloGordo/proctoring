# BREAKPOINT · Examen completo por HTTP de 250 a 3.000 estudiantes hasta que cae, con el autoescalador sumando réplicas

**Tipo:** Estrés hasta la caída · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-14T22:26:44Z · **Commit:** `e3da247` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Solo la API por HTTP (examen completo con Locust, sin cámara ni voz) con el autoescalador de producción sobre las réplicas del entorno aislado: cuántos estudiantes caben antes de que caiga.













## Cómo se reproduce

```bash
python tests/evidencia.py BREAKPOINT --corridas 1
```

Comando ejecutado en `tests/carga/`:

```bash
uv run -q python quiebre.py --salida corridas/BREAKPOINT/corrida-01
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/carga/quiebre.py`
- `tests/carga/locustfile.py`
- `deploy/autoescalado/autoescalador.py`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`autoescalado.csv`](autoescalado.csv)
- [`autoescalador.log`](autoescalador.log)
- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`paso-244-recursos.csv`](paso-244-recursos.csv)
- [`paso-244.html`](paso-244.html)
- [`paso-244_exceptions.csv`](paso-244_exceptions.csv)
- [`paso-244_failures.csv`](paso-244_failures.csv)
- [`paso-244_stats.csv`](paso-244_stats.csv)
- [`paso-244_stats_history.csv`](paso-244_stats_history.csv)
- [`report.md`](report.md)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/carga/corridas/BREAKPOINT/corrida-01/`. Duración total de la corrida: 332.2 s; código de salida 0._
