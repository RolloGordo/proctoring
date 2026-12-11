# Estrés escalonado con todos los servicios

Corrida del 2026-12-11 en el VPS de pruebas (6 vCPU, 11960 MiB). Escalones de 3 min; producción siguió encendida en la misma máquina, así que las cifras del VPS la incluyen.

## Resultados por escalón

| Estudiantes | Peticiones | Errores | RPS | p95 HTTP (ms) | Peor endpoint (p95) | Rostro P90 modelo (ms) | Audio p95 evento→análisis (ms) | Audio analizados | CPU VPS máx | RAM VPS máx (MiB) | kbps/estudiante | Cumple |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 375 | 0.00 % | 2.1 | 650 | alerta visible al docente (2500) | 549 | 9404 | 1/1 | 53.4 % | 4914 | 64.5 | no: p95 HTTP 650 ms > 500; rostro P90 549 ms > 500 |
| 5 | 593 | 0.00 % | 3.3 | 1700 | alerta visible al docente (2300) | 2186 | 9650 | 5/5 | 63.1 % | 5259 | 59.1 | no: p95 HTTP 1700 ms > 500; rostro P90 2186 ms > 500 |
| 10 | 815 | 0.00 % | 4.6 | 2400 | alerta visible al docente (3200) | 926 | 16329 | 10/10 | 86.7 % | 5327 | 56.5 | no: p95 HTTP 2400 ms > 500; audio p95 16329 ms, 10/10 analizados; rostro P90 926 ms > 500 |
| 30 | 1824 | 0.00 % | 10.3 | 2900 | alerta visible al docente (4100) | 1639 | 64879 | 30/30 | 97.7 % | 5797 | 45.4 | no: p95 HTTP 2900 ms > 500; audio p95 64879 ms, 30/30 analizados; rostro P90 1639 ms > 500 |
| 50 | 2573 | 0.00 % | 14.4 | 3600 | ingreso: matrícula (5400) | 1445 | 152967 | 50/50 | 95.6 % | 5843 | 21.8 | no: p95 HTTP 3600 ms > 500; audio p95 152967 ms, 50/50 analizados; rostro P90 1445 ms > 500 |
| 100 | 3575 | 0.00 % | 20.3 | 6000 | ingreso: matrícula (9000) | 1616 | 293343 | 100/100 | 97.4 % | 5874 | 7.2 | no: p95 HTTP 6000 ms > 500; audio p95 293343 ms, 100/100 analizados; rostro P90 1616 ms > 500 |
| 300 | 5694 | 0.65 % | 31.7 | 8800 | alerta visible al docente (14000) | 1407 | 810434 | 183/300 | 96.8 % | 6016 | 2.1 | no: p95 HTTP 8800 ms > 500; audio p95 810434 ms, 183/300 analizados; rostro P90 1407 ms > 500 |

## Capacidad y umbral para escalar

- Memoria: 5392 MiB de base + **2.59 MiB por estudiante** (recta ajustada a los picos). Al 85 % de la RAM del VPS: **≈ 1842 estudiantes**.
- CPU: 78.3 % de base + **0.086 % por estudiante**. Al 80 % de la CPU: **≈ 20 estudiantes**.
- Último escalón que cumple todos los presupuestos: **0**; primero que incumple: **1**.

Por dimensión (último escalón que cumple → primero que incumple):

- API, p95 HTTP: 0 → 1
- API, tasa de errores: 300 → ninguno
- Verificación facial, P90 del modelo: 0 → 1
- Análisis de voz, p95 evento→análisis: 5 → 10

Presupuestos: p95 HTTP ≤ 500 ms, errores ≤ 1 %, audio p95 ≤ 10 s con todos analizados, rostro P90 ≤ 500 ms (tiempo del modelo). El umbral para escalar en horizontal es el menor de: el primer escalón que incumple, y los estudiantes a los que se llega al 80 % de CPU o al 85 % de RAM.

## Contenedores en el escalón más alto

| Grupo | CPU máx (% de un núcleo, sumando réplicas) | Memoria máx (MiB) |
|---|---:|---:|
| api (réplicas) | 314 | 341 |
| auth | 27 | 21 |
| balanceador | 24 | 18 |
| kong | 101 | 198 |
| postgres | 82 | 220 |
| postgrest | 88 | 53 |
| prod: api | 112 | 166 |
| prod: traefik | 18 | 34 |
| prod: web | 19 | 18 |
| realtime | 68 | 153 |
| redis | 43 | 14 |
| storage | 78 | 117 |
| worker IA | 514 | 1498 |

_Generado por `tests/carga/escalones.py` a partir de `metrics.json`; los CSV y HTML de cada escalón están en esta carpeta._
