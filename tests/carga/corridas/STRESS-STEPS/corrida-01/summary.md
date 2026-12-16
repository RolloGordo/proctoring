# STRESS-STEPS · Carga escalonada 1→5→10→30→50→100→300 estudiantes con todos los servicios (cámara, audio, transcripción)

**Tipo:** Estrés · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-11T00:51:59Z · **Commit:** `543fad1` (`feat/EN-037-registro-y-validaciones`)

**Qué cubre:** Un examen real con todos los servicios a la vez: HTTP de la API, verificación de rostro, capturas a Storage y voz con transcripción y similitud en el worker de IA.
























## Cómo se reproduce

```bash
python tests/evidencia.py STRESS-STEPS
```

Comando ejecutado en `tests/carga/`:

```bash
uv run -q --with scikit-image python escalones.py --salida ../../docs/evidence/STRESS-STEPS
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA.

## Código de la prueba

- `tests/carga/escalones.py`
- `tests/carga/locustfile.py`
- `tests/carga/completa/ia_audio.py`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`g-escalones.png`](g-escalones.png)
- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`report.md`](report.md)
- [`run.json`](run.json)
- [`step-1-ai.json`](step-1-ai.json)
- [`step-1-host.csv`](step-1-host.csv)
- [`step-1-resources.csv`](step-1-resources.csv)
- [`step-1.html`](step-1.html)
- [`step-10-ai.json`](step-10-ai.json)
- [`step-10-host.csv`](step-10-host.csv)
- [`step-10-resources.csv`](step-10-resources.csv)
- [`step-10.html`](step-10.html)
- [`step-100-ai.json`](step-100-ai.json)
- [`step-100-host.csv`](step-100-host.csv)
- [`step-100-resources.csv`](step-100-resources.csv)
- [`step-100.html`](step-100.html)
- [`step-100_exceptions.csv`](step-100_exceptions.csv)
- [`step-100_failures.csv`](step-100_failures.csv)
- [`step-100_stats.csv`](step-100_stats.csv)
- [`step-100_stats_history.csv`](step-100_stats_history.csv)
- [`step-10_exceptions.csv`](step-10_exceptions.csv)
- [`step-10_failures.csv`](step-10_failures.csv)
- [`step-10_stats.csv`](step-10_stats.csv)
- [`step-10_stats_history.csv`](step-10_stats_history.csv)
- [`step-1_exceptions.csv`](step-1_exceptions.csv)
- [`step-1_failures.csv`](step-1_failures.csv)
- [`step-1_stats.csv`](step-1_stats.csv)
- [`step-1_stats_history.csv`](step-1_stats_history.csv)
- [`step-30-ai.json`](step-30-ai.json)
- [`step-30-host.csv`](step-30-host.csv)
- [`step-30-resources.csv`](step-30-resources.csv)
- [`step-30.html`](step-30.html)
- [`step-300-ai.json`](step-300-ai.json)
- [`step-300-host.csv`](step-300-host.csv)
- [`step-300-resources.csv`](step-300-resources.csv)
- [`step-300.html`](step-300.html)
- [`step-300_exceptions.csv`](step-300_exceptions.csv)
- [`step-300_failures.csv`](step-300_failures.csv)
- [`step-300_stats.csv`](step-300_stats.csv)
- [`step-300_stats_history.csv`](step-300_stats_history.csv)
- [`step-30_exceptions.csv`](step-30_exceptions.csv)
- [`step-30_failures.csv`](step-30_failures.csv)
- [`step-30_stats.csv`](step-30_stats.csv)
- [`step-30_stats_history.csv`](step-30_stats_history.csv)
- [`step-5-ai.json`](step-5-ai.json)
- [`step-5-host.csv`](step-5-host.csv)
- [`step-5-resources.csv`](step-5-resources.csv)
- [`step-5.html`](step-5.html)
- [`step-50-ai.json`](step-50-ai.json)
- [`step-50-host.csv`](step-50-host.csv)
- [`step-50-resources.csv`](step-50-resources.csv)
- [`step-50.html`](step-50.html)
- [`step-50_exceptions.csv`](step-50_exceptions.csv)
- [`step-50_failures.csv`](step-50_failures.csv)
- [`step-50_stats.csv`](step-50_stats.csv)
- [`step-50_stats_history.csv`](step-50_stats_history.csv)
- [`step-5_exceptions.csv`](step-5_exceptions.csv)
- [`step-5_failures.csv`](step-5_failures.csv)
- [`step-5_stats.csv`](step-5_stats.csv)
- [`step-5_stats_history.csv`](step-5_stats_history.csv)

_Generado por `tests/evidencia.py` en `docs/evidence/STRESS-STEPS/`. Duración total de la corrida: 3250.5 s; código de salida 0._
