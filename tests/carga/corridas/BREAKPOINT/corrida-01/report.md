# Punto de quiebre con escalamiento horizontal

Solo la API por HTTP: examen completo con Locust, sin cámara ni voz. El autoescalador de producción corre sobre las réplicas de la API del entorno aislado (mínimo 2, máximo 5; sube si la CPU media pasa del 70 % durante 45 s).

Un escalón cae si los errores pasan del 5 % o el p95 pasa de 15 s.

| Estudiantes | Peticiones | Errores | Mediana | p95 | p99 | Peticiones/s | Réplicas (mín→máx) | CPU media máx | ¿Cae? |
|---:|---:|---:|---:|---:|---:|---:|---|---:|---|
| 240 | 5983 | 6.10 % | 150 ms | 2600 ms | 3300 ms | 19.1 | 2 → 2 | 92.3 % | **sí** |

**Se cae con 240 estudiantes simultáneos.**

El autoescalador no necesitó agregar réplicas.
