# Punto de quiebre con escalamiento horizontal

Solo la API por HTTP: examen completo con Locust, sin cámara ni voz. El autoescalador de producción corre sobre las réplicas de la API del entorno aislado (mínimo 2, máximo 5; sube si la CPU media pasa del 70 % durante 45 s).

Un escalón cae si los errores pasan del 5 % o el p95 pasa de 15 s.

| Estudiantes | Peticiones | Errores | Mediana | p95 | p99 | Peticiones/s | Réplicas (mín→máx) | CPU media máx | ¿Cae? |
|---:|---:|---:|---:|---:|---:|---:|---|---:|---|
| 240 | 5831 | 0.00 % | 290 ms | 4800 ms | 6200 ms | 18.7 | 2 → 2 | 84.9 % | no |
| 480 | 10598 | 0.00 % | 920 ms | 9300 ms | 13000 ms | 33.4 | 2 → 4 | 104.0 % | no |
| 1020 | 21748 | 0.00 % | 3800 ms | 11000 ms | 14000 ms | 66.2 | 4 → 4 | 79.6 % | no |
| 1500 | 29202 | 0.00 % | 6800 ms | 16000 ms | 18000 ms | 86.1 | 4 → 5 | 76.7 % | **sí** |

**Se cae con 1500 estudiantes simultáneos.**

El autoescalador agregó la primera réplica a las 2026-12-14T23:27:20+00:00 UTC (2->3 réplicas, CPU media 97.3 %). Cada decisión está en `autoescalado.csv`.
