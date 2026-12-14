# Estrés escalonado con todos los servicios

Corrida del 2026-12-14 en el VPS de pruebas (6 vCPU, 11960 MiB). Escalones de 3 min; producción siguió encendida en la misma máquina, así que las cifras del VPS la incluyen.

## Resultados por escalón

| Estudiantes | Peticiones | Errores | RPS | p95 HTTP (ms) | Peor endpoint (p95) | Rostro P90 modelo (ms) | Audio p95 evento→análisis (ms) | Audio analizados | CPU VPS máx | RAM VPS máx (MiB) | kbps/estudiante | Cumple |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 377 | 0.00 % | 2.1 | 190 | alerta visible al docente (2200) | 935 | 8376 | 1/1 | 47.0 % | 4874 | 52.6 | no: rostro P90 935 ms > 500 |
| 5 | 591 | 0.00 % | 3.3 | 1900 | alerta visible al docente (2400) | 729 | 9530 | 5/5 | 70.2 % | 5219 | 61.8 | no: p95 HTTP 1900 ms > 500; rostro P90 729 ms > 500 |
| 10 | 846 | 0.00 % | 4.8 | 2000 | alerta visible al docente (2500) | 1221 | 14642 | 10/10 | 81.1 % | 5278 | 60.1 | no: p95 HTTP 2000 ms > 500; audio p95 14642 ms, 10/10 analizados; rostro P90 1221 ms > 500 |
| 30 | 1835 | 0.00 % | 10.2 | 2300 | alerta visible al docente (2800) | 1559 | 29351 | 30/30 | 97.0 % | 5570 | 54.1 | no: p95 HTTP 2300 ms > 500; audio p95 29351 ms, 30/30 analizados; rostro P90 1559 ms > 500 |
| 50 | 2574 | 0.00 % | 14.5 | 3400 | alerta visible al docente (4200) | 1646 | 113628 | 50/50 | 97.6 % | 5655 | 27.2 | no: p95 HTTP 3400 ms > 500; audio p95 113628 ms, 50/50 analizados; rostro P90 1646 ms > 500 |
| 100 | 4553 | 0.00 % | 25.4 | 4500 | alerta visible al docente (6500) | 1107 | 206813 | 100/100 | 97.4 % | 5751 | 10.5 | no: p95 HTTP 4500 ms > 500; audio p95 206813 ms, 100/100 analizados; rostro P90 1107 ms > 500 |
| 300 | 6643 | 0.74 % | 37.1 | 5500 | alerta visible al docente (12000) | 1088 | 771044 | 203/300 | 97.5 % | 5924 | 2.4 | no: p95 HTTP 5500 ms > 500; audio p95 771044 ms, 203/300 analizados; rostro P90 1088 ms > 500 |

## Capacidad y umbral para escalar

- Memoria: 5287 MiB de base + **2.55 MiB por estudiante** (recta ajustada a los picos). Al 85 % de la RAM del VPS: **≈ 1916 estudiantes**.
- CPU: 77.4 % de base + **0.093 % por estudiante**. Al 80 % de la CPU: **≈ 28 estudiantes**.
- Último escalón que cumple todos los presupuestos: **0**; primero que incumple: **1**.

Por dimensión (último escalón que cumple → primero que incumple):

- API, p95 HTTP: 1 → 5
- API, tasa de errores: 300 → ninguno
- Verificación facial, P90 del modelo: 0 → 1
- Análisis de voz, p95 evento→análisis: 5 → 10

Presupuestos: p95 HTTP ≤ 500 ms, errores ≤ 1 %, audio p95 ≤ 10 s con todos analizados, rostro P90 ≤ 500 ms (tiempo del modelo). El umbral para escalar en horizontal es el menor de: el primer escalón que incumple, y los estudiantes a los que se llega al 80 % de CPU o al 85 % de RAM.

## Contenedores en el escalón más alto

| Grupo | CPU máx (% de un núcleo, sumando réplicas) | Memoria máx (MiB) |
|---|---:|---:|
| api (réplicas) | 200 | 374 |
| auth | 29 | 18 |
| balanceador | 12 | 21 |
| kong | 53 | 207 |
| postgres | 68 | 246 |
| postgrest | 71 | 70 |
| prod: api | 93 | 150 |
| prod: traefik | 14 | 45 |
| prod: web | 28 | 18 |
| realtime | 33 | 218 |
| redis | 56 | 10 |
| storage | 52 | 123 |
| worker IA | 634 | 1471 |

_Generado por `tests/carga/escalones.py` a partir de `metrics.json`; los CSV y HTML de cada escalón están en esta carpeta._
