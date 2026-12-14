# LOAD — Exámenes completos con 60, 300 y 1.020 estudiantes a la vez (Locust)

- **Tipo:** Carga
- **Fecha de la corrida:** 02/12/2026 · commit `2d424f5`
- **Qué cubre:** Solo la API por HTTP, como la usa un examen real: ingreso con código, sala de espera, preguntas, respuestas, señales JSON y entrega, más el docente refrescando la sala y las alertas. **No** incluye cámara, audio, transcripción ni Realtime: los 1.020 estudiantes no son «con todo encendido». Eso lo miden STRESS-STEPS (todos los servicios) y AI-VOICE-QUEUE (la voz).
- **Entorno:** Servidor de pruebas: VPS Contabo (6 vCPU, 12 GB RAM, Ubuntu 24.04). Entorno aislado: Supabase local, réplicas de la API (1 CPU y 512 MB cada una; 2 para 60 y 300 estudiantes, 4 para 1.000) detrás de nginx, Redis. Generador de carga: Locust 2 con su interfaz web, en el mismo servidor. Producción siguió en línea durante la prueba, en el mismo VPS.
- **Código:** tests/carga/locustfile.py, tests/carga/preparar.py, tests/carga/recursos.py, tests/carga/docker-compose.carga.yml, tests/carga/nginx.conf, tests/evidencias/ev_carga.py.

Se mide si la plataforma soporta exámenes reales con muchos estudiantes a la vez sin perder rendimiento: usuarios virtuales que rinden el examen completo, como lo haría una persona, mientras se mide el tiempo de respuesta de cada operación, los errores y el uso de recursos de cada componente. Se evalúa:

- Tiempo de respuesta (mediana, p95, p99) de cada operación.
- Tasa de errores.
- El pico de entregas del último minuto.
- Uso de CPU y memoria de la API, la base y los demás componentes.
- Cómo cambia todo al pasar de 60 a 300 y a 1.000 estudiantes.

## Resultados

| Métrica | Valor | Meta | Evaluación |
|---|---|---|---|
| 60 estudiantes · errores | 0 de 1.895 | < 1 % | Cumple |
| 60 estudiantes · p95 de todas las operaciones | 280 ms | < 500 ms | Cumple |
| 60 estudiantes · solicitudes por segundo (media) | 5,1 | — | — |
| 300 estudiantes · errores | 0 de 9.498 | < 1 % | Cumple |
| 300 estudiantes · p95 de todas las operaciones | 490 ms | < 500 ms | Cumple |
| 300 estudiantes · solicitudes por segundo (media) | 23,8 | — | — |
| 1020 estudiantes · errores | 4 de 25.257 | < 1 % | Cumple |
| 1020 estudiantes · p95 de todas las operaciones | 8700 ms | < 500 ms | No cumple |
| 1020 estudiantes · solicitudes por segundo (media) | 60,1 | — | — |

## Escenarios

### 60 estudiantes rindiendo a la vez

1 examen(es) de 60 estudiantes cada uno, con su docente: 61 usuarios virtuales en total.

Se atendieron 1.895 solicitudes con 0 errores. La mediana fue de 110 ms y el p95 de 280 ms. Las operaciones más lentas en p95 fueron: examen: preguntas (380 ms); examen: guardar respuestas (370 ms); entrega (340 ms).

### 300 estudiantes rindiendo a la vez

5 examen(es) de 60 estudiantes cada uno, con su docente: 305 usuarios virtuales en total.

Se atendieron 9.498 solicitudes con 0 errores. La mediana fue de 130 ms y el p95 de 490 ms. Las operaciones más lentas en p95 fueron: entrega (810 ms); examen: guardar respuestas (680 ms); examen: preguntas (520 ms).

### 1020 estudiantes rindiendo a la vez

17 examen(es) de 60 estudiantes cada uno, con su docente: 1037 usuarios virtuales en total.

Se atendieron 25.257 solicitudes con 4 errores. La mediana fue de 3400 ms y el p95 de 8700 ms. Las operaciones más lentas en p95 fueron: examen: guardar respuestas (10000 ms); entrega (9400 ms); examen: preguntas (8100 ms).

## Lo que no cumplió

- 300 estudiantes rindiendo a la vez: Percentil 95 de guardar una respuesta → 680 ms
- 300 estudiantes rindiendo a la vez: CPU máxima de las 2 réplicas de la API → 202 % (media 75 %)
- 1020 estudiantes rindiendo a la vez: Percentil 95 de todas las operaciones → 8700 ms (mediana 3400 ms)
- 1020 estudiantes rindiendo a la vez: Percentil 95 de guardar una respuesta → 10000 ms
- 1020 estudiantes rindiendo a la vez: Percentil 95 de entregar el examen (todos en el último minuto) → 9400 ms

## Archivos de esta carpeta

- `codigo-docente.png`
- `codigo-estudiante.png`
- `escenarios.json`
- `examen-60-consola.png`
- `examen-60-durante-charts.png`
- `examen-60-durante-failures.png`
- `examen-60-durante-statistics.png`
- `examen-60-final-charts.png`
- `examen-60-final-failures.png`
- `examen-60-final-statistics.png`
- `examen-60-recursos.csv`
- `examen-60-recursos.png`
- `examen-60-salida.txt`
- `examen-60.html`
- `examen-60_exceptions.csv`
- `examen-60_failures.csv`
- `examen-60_stats.csv`
- `examen-60_stats_history.csv`
- `g-cpu.png`
- `g-escala.png`
- `g-p95.png`
- `resultados.json`
- `simultaneo-1000-consola.png`
- `simultaneo-1000-durante-charts.png`
- `simultaneo-1000-durante-failures.png`
- `simultaneo-1000-durante-statistics.png`
- `simultaneo-1000-final-charts.png`
- `simultaneo-1000-final-failures.png`
- `simultaneo-1000-final-statistics.png`
- `simultaneo-1000-recursos.csv`
- `simultaneo-1000-recursos.png`
- `simultaneo-1000-salida.txt`
- `simultaneo-1000.html`
- `simultaneo-1000_exceptions.csv`
- `simultaneo-1000_failures.csv`
- `simultaneo-1000_stats.csv`
- `simultaneo-1000_stats_history.csv`
- `simultaneo-300-consola.png`
- `simultaneo-300-durante-charts.png`
- `simultaneo-300-durante-failures.png`
- `simultaneo-300-durante-statistics.png`
- `simultaneo-300-final-charts.png`
- `simultaneo-300-final-failures.png`
- `simultaneo-300-final-statistics.png`
- `simultaneo-300-recursos.csv`
- `simultaneo-300-recursos.png`
- `simultaneo-300-salida.txt`
- `simultaneo-300.html`
- `simultaneo-300_exceptions.csv`
- `simultaneo-300_failures.csv`
- `simultaneo-300_stats.csv`
- `simultaneo-300_stats_history.csv`
