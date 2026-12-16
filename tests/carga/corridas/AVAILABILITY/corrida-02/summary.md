# AVAILABILITY · MTTR con caídas provocadas (una réplica, todas, Redis) y MTBF observado en producción

**Tipo:** Disponibilidad · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-14T21:28:40Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Réplicas de la API y Redis del entorno aislado (caídas provocadas) y el historial de producción.

















## Cómo se reproduce

```bash
python tests/evidencia.py AVAILABILITY --corridas 1
```

Comando ejecutado en `tests/carga/`:

```bash
uv run -q python disponibilidad.py --salida corridas/AVAILABILITY/corrida-02 --repeticiones 10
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
- [`probe-redis-10.csv`](probe-redis-10.csv)
- [`probe-redis-2.csv`](probe-redis-2.csv)
- [`probe-redis-3.csv`](probe-redis-3.csv)
- [`probe-redis-4.csv`](probe-redis-4.csv)
- [`probe-redis-5.csv`](probe-redis-5.csv)
- [`probe-redis-6.csv`](probe-redis-6.csv)
- [`probe-redis-7.csv`](probe-redis-7.csv)
- [`probe-redis-8.csv`](probe-redis-8.csv)
- [`probe-redis-9.csv`](probe-redis-9.csv)
- [`probe-todas-las-replicas-1.csv`](probe-todas-las-replicas-1.csv)
- [`probe-todas-las-replicas-10.csv`](probe-todas-las-replicas-10.csv)
- [`probe-todas-las-replicas-2.csv`](probe-todas-las-replicas-2.csv)
- [`probe-todas-las-replicas-3.csv`](probe-todas-las-replicas-3.csv)
- [`probe-todas-las-replicas-4.csv`](probe-todas-las-replicas-4.csv)
- [`probe-todas-las-replicas-5.csv`](probe-todas-las-replicas-5.csv)
- [`probe-todas-las-replicas-6.csv`](probe-todas-las-replicas-6.csv)
- [`probe-todas-las-replicas-7.csv`](probe-todas-las-replicas-7.csv)
- [`probe-todas-las-replicas-8.csv`](probe-todas-las-replicas-8.csv)
- [`probe-todas-las-replicas-9.csv`](probe-todas-las-replicas-9.csv)
- [`probe-una-replica-de-la-api-1.csv`](probe-una-replica-de-la-api-1.csv)
- [`probe-una-replica-de-la-api-10.csv`](probe-una-replica-de-la-api-10.csv)
- [`probe-una-replica-de-la-api-2.csv`](probe-una-replica-de-la-api-2.csv)
- [`probe-una-replica-de-la-api-3.csv`](probe-una-replica-de-la-api-3.csv)
- [`probe-una-replica-de-la-api-4.csv`](probe-una-replica-de-la-api-4.csv)
- [`probe-una-replica-de-la-api-5.csv`](probe-una-replica-de-la-api-5.csv)
- [`probe-una-replica-de-la-api-6.csv`](probe-una-replica-de-la-api-6.csv)
- [`probe-una-replica-de-la-api-7.csv`](probe-una-replica-de-la-api-7.csv)
- [`probe-una-replica-de-la-api-8.csv`](probe-una-replica-de-la-api-8.csv)
- [`probe-una-replica-de-la-api-9.csv`](probe-una-replica-de-la-api-9.csv)
- [`report.md`](report.md)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/carga/corridas/AVAILABILITY/corrida-02/`. Duración total de la corrida: 713.6 s; código de salida 0._
