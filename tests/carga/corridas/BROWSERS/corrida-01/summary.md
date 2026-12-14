# BROWSERS — 8 navegadores Chromium reales rindiendo con la supervisión encendida

- **Tipo:** Extremo a extremo bajo carga
- **Fecha de la corrida:** 2026-11-18 · commit `c5861ba`
- **Qué cubre:** La web real del examen en Chromium con la supervisión encendida: cámara (video de prueba de Chromium), micrófono (un WAV), detectores de MediaPipe en el navegador, envío de señales y la vista en vivo del docente. Sin la app de escritorio.
- **Entorno:** Entorno aislado en el VPS de producción (Contabo, 6 vCPU, 12 GB): Supabase local, 3 réplicas de la API (1 CPU y 512 MB cada una), Redis y 2 workers de IA de producción. La producción siguió encendida en la misma máquina. Chromium con cámara y micrófono de prueba.
- **Código:** tests/carga/video/carga_video.py
- **Comando:** `uv run python video/carga_video.py (paso navegadores)`
- **Resultado:** medición completa; defecto encontrado (corregido en #120)

## Resultados

| Métrica | Valor |
|---|---:|
| Estudiantes que entraron | 8 de 8 |
| Minutos | 3.0 |
| Señales enviadas | 8 (face_absent: 8) |
| Envío de señal p50 / p95 | 266 ms / 328 ms |
| Errores al enviar | 0 |
| Alertas generadas | 0 |
| FPS de la vista del docente (media / mínimo) | 2,1 / 1,5 |

Ninguna señal llegó a alerta: el rostro ausente se informaba con 3 s aunque durara minutos. Se corrigió en el PR #120 (los detectores informan su duración real); quedó registrado como defecto en el informe del 18/11.

## Archivos de esta carpeta

- `navegadores.json`
