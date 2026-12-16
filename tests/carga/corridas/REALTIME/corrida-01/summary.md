# REALTIME — Alertas en vivo por Supabase Realtime con 300 y 600 estudiantes haciendo trampa a la vez

- **Tipo:** Concurrencia (tiempo real)
- **Fecha de la corrida:** 2026-11-18 · commit `c5861ba`
- **Qué cubre:** WebSocket de Supabase Realtime y la API: los estudiantes mandan señales por HTTP y el docente las recibe en vivo. Sin cámara ni audio: las señales son las que mandaría el cliente.
- **Entorno:** Entorno aislado en el VPS de producción (Contabo, 6 vCPU, 12 GB): Supabase local, 3 réplicas de la API (1 CPU y 512 MB cada una), Redis y 2 workers de IA de producción. La producción siguió encendida en la misma máquina.
- **Código:** tests/carga/completa/tiempo_real.py
- **Comando:** `uv run python completa/tiempo_real.py (paso realtime-N)`
- **Resultado:** medición completa (meta: alerta al docente < 5 s)

## Resultados

| Estudiantes | Canales suscritos / pedidos | Señales vistas por el docente | Alertas perdidas | Alerta al docente p50 | p95 | p99 |
|---:|---:|---:|---:|---:|---:|---:|
| 300 | 225 / 305 | 2874 de 2874 | 1 de 2458 | 639 ms | 3,1 s | 4,7 s |
| 600 | 227 / 610 | 1233 de 1233 | 0 de 1048 | 488 ms | 1,5 s | 3,6 s |

Los canales que no llegan a suscribirse son el límite de conexiones del plan gratuito de Supabase (~200); está en ADR-0011.

## Archivos de esta carpeta

- `realtime-300-recursos.csv`
- `realtime-300.json`
- `realtime-600-recursos.csv`
- `realtime-600.json`
