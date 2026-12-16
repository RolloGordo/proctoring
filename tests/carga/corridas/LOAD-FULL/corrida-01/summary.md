# LOAD-FULL — Examen completo de 60 a 540 estudiantes, todos los módulos y 20 minutos seguidos (Locust)

- **Tipo:** Carga y resistencia
- **Fecha de la corrida:** 2026-11-18 · commit `c5861ba`
- **Qué cubre:** La API por HTTP como la usa un examen real (ingreso con código, sala de espera, preguntas, respuestas, señales JSON de todos los módulos y entrega) y el docente refrescando la sala y las alertas. **No** incluye cámara, audio ni transcripción: eso lo miden STRESS-STEPS y AI-VOICE-QUEUE.
- **Entorno:** Entorno aislado en el VPS de producción (Contabo, 6 vCPU, 12 GB): Supabase local, 3 réplicas de la API (1 CPU y 512 MB cada una), Redis y 2 workers de IA de producción. La producción siguió encendida en la misma máquina.
- **Código:** tests/carga/locustfile.py, tests/carga/recursos.py, tests/carga/completa/informe_completo.py
- **Comando:** `~/bateria.sh en el VPS (pasos bc-*); informe: uv run python completa/informe_completo.py resultados/`
- **Resultado:** medición completa (metas en informe.html)

## Resultados por escenario

| Escenario | Peticiones | Fallos | Mediana | p95 | p99 |
|---|---:|---:|---:|---:|---:|
| Examen completo, 60 estudiantes | 1.853 | 0 | 120 ms | 910 ms | 2,8 s |
| Examen completo, 300 estudiantes | 8.500 | 0 | 280 ms | 7,3 s | 11,0 s |
| Examen completo, 540 estudiantes (punto de quiebre) | 12.200 | 1 | 4,7 s | 12,0 s | 18,0 s |
| Todos los módulos a la vez, 60 estudiantes | 6.438 | 0 | 280 ms | 4,7 s | 7,9 s |
| Todos los módulos a la vez, 300 estudiantes | 21.899 | 0 | 2,3 s | 15,0 s | 20,0 s |
| Resistencia: 120 estudiantes durante 20 minutos | 13.830 | 0 | 210 ms | 2,6 s | 5,1 s |

Fuente: la fila `Aggregated` de cada `*_stats.csv`. El análisis completo, con el uso de CPU y memoria de cada componente, está en `informe.html`.

## Archivos de esta carpeta

- `bc-examen-300-recursos.csv`
- `bc-examen-300.html`
- `bc-examen-300_exceptions.csv`
- `bc-examen-300_failures.csv`
- `bc-examen-300_stats.csv`
- `bc-examen-300_stats_history.csv`
- `bc-examen-540-recursos.csv`
- `bc-examen-540.html`
- `bc-examen-540_exceptions.csv`
- `bc-examen-540_failures.csv`
- `bc-examen-540_stats.csv`
- `bc-examen-540_stats_history.csv`
- `bc-examen-60-recursos.csv`
- `bc-examen-60.html`
- `bc-examen-60_exceptions.csv`
- `bc-examen-60_failures.csv`
- `bc-examen-60_stats.csv`
- `bc-examen-60_stats_history.csv`
- `bc-infr-300-recursos.csv`
- `bc-infr-300.html`
- `bc-infr-300_exceptions.csv`
- `bc-infr-300_failures.csv`
- `bc-infr-300_stats.csv`
- `bc-infr-300_stats_history.csv`
- `bc-infr-60-recursos.csv`
- `bc-infr-60.html`
- `bc-infr-60_exceptions.csv`
- `bc-infr-60_failures.csv`
- `bc-infr-60_stats.csv`
- `bc-infr-60_stats_history.csv`
- `bc-soak-120-recursos.csv`
- `bc-soak-120.html`
- `bc-soak-120_exceptions.csv`
- `bc-soak-120_failures.csv`
- `bc-soak-120_stats.csv`
- `bc-soak-120_stats_history.csv`
- `informe.html`
- `resumen.html`
