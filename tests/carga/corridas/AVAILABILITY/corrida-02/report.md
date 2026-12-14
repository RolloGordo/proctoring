# Disponibilidad: MTTR y MTBF

Corrida del 2026-12-14.

## MTTR (entorno aislado, caídas provocadas)

| Escenario | Repeticiones | MTTR medio (s) | Peor (s) | Peticiones fallidas que vio el cliente (media) | Corte visible medio (s) |
|---|---:|---:|---:|---:|---:|
| una-replica-de-la-api | 10 | 1.4 | 2.4 | 0.3 | 0.07 |
| todas-las-replicas | 10 | 13.48 | 24.75 | 112.5 | 12.39 |
| redis | 10 | 1.23 | 1.76 | 0.0 | 0.0 |

La recuperación cuenta desde la caída hasta que el contenedor corre otra vez (Docker lo reinicia) y la API responde por el balanceador. El corte visible es lo que notó un cliente que pide cada 100 ms.

## MTBF (producción, historial de Swarm)

| Servicio | Horas observadas | Tareas en historial | Fallos | MTBF (h) |
|---|---:|---:|---:|---:|
| ai-worker-rrcohr | 808.0 | 10 | 0 | > 808.0 (sin fallos) |
| api-m4kgbc | 808.3 | 14 | 0 | > 808.3 (sin fallos) |
| redis-60aco2 | 808.4 | 5 | 0 | > 808.4 (sin fallos) |
| web-5gzl1w | 717.4 | 10 | 0 | > 717.4 (sin fallos) |

Disponibilidad estimada de la API = MTBF / (MTBF + MTTR) = **99.9995 %** (con el MTBF como cota inferior, es también una cota inferior).

Swarm guarda pocas tareas por servicio: el MTBF es una cota inferior sobre la ventana observada, no una media de muchos fallos.

_Generado por `tests/carga/disponibilidad.py` a partir de `metrics.json`._
