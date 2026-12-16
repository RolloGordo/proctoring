# AVAILABILITY · MTTR con caídas provocadas (una réplica, todas, Redis) y MTBF observado en producción

**Tipo:** Disponibilidad · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-10T18:24:06Z · **Commit:** `8d19000` (`feat/EN-037-registro-y-validaciones`)

**Qué cubre:** Réplicas de la API y Redis del entorno aislado (caídas provocadas) y el historial de producción.
























## Cómo se reproduce

```bash
python tests/evidencia.py AVAILABILITY
```

Comando ejecutado en `tests/carga/`:

```bash
uv run -q python disponibilidad.py --salida ../../docs/evidence/AVAILABILITY
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA; sudo sin contraseña para matar procesos; lectura de Docker Swarm de producción.

## Código de la prueba

- `tests/carga/disponibilidad.py`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`probe-redis-1.csv`](probe-redis-1.csv)
- [`probe-redis-2.csv`](probe-redis-2.csv)
- [`probe-redis-3.csv`](probe-redis-3.csv)
- [`probe-todas-las-replicas-1.csv`](probe-todas-las-replicas-1.csv)
- [`probe-todas-las-replicas-2.csv`](probe-todas-las-replicas-2.csv)
- [`probe-todas-las-replicas-3.csv`](probe-todas-las-replicas-3.csv)
- [`probe-una-replica-de-la-api-1.csv`](probe-una-replica-de-la-api-1.csv)
- [`probe-una-replica-de-la-api-2.csv`](probe-una-replica-de-la-api-2.csv)
- [`probe-una-replica-de-la-api-3.csv`](probe-una-replica-de-la-api-3.csv)
- [`report.md`](report.md)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `docs/evidence/AVAILABILITY/`. Duración total de la corrida: 216.8 s; código de salida 0._
