# Disponibilidad: MTTR y MTBF

Corrida del 2026-12-10.

## MTTR (entorno aislado, caídas provocadas)

| Escenario | Repeticiones | MTTR medio (s) | Peor (s) | Peticiones fallidas que vio el cliente (media) | Corte visible medio (s) |
|---|---:|---:|---:|---:|---:|
| una-replica-de-la-api | 3 | 1.7 | 2.35 | 0.7 | 0.07 |
| todas-las-replicas | 3 | 13.45 | 13.95 | 106.3 | 12.61 |
| redis | 3 | 0.92 | 1.04 | 0.0 | 0.0 |

La recuperación cuenta desde la caída hasta que el contenedor corre otra vez (Docker lo reinicia) y la API responde por el balanceador. El corte visible es lo que notó un cliente que pide cada 100 ms.

## MTBF (producción, historial de Swarm)

| Servicio | Horas observadas | Tareas en historial | Fallos | MTBF (h) |
|---|---:|---:|---:|---:|
| ai-worker-rrcohr | 709.0 | 10 | 1 | 709.0 |
| api-m4kgbc | 709.3 | 14 | 0 | > 709.3 (sin fallos) |
| redis-60aco2 | 709.3 | 5 | 0 | > 709.3 (sin fallos) |
| web-5gzl1w | 618.3 | 10 | 0 | > 618.3 (sin fallos) |

Disponibilidad estimada de la API = MTBF / (MTBF + MTTR) = **99.9995 %** (con el MTBF como cota inferior, es también una cota inferior).

Swarm guarda pocas tareas por servicio: el MTBF es una cota inferior sobre la ventana observada, no una media de muchos fallos.

_Generado por `tests/carga/disponibilidad.py` a partir de `metrics.json`._
