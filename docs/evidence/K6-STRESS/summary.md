# K6-STRESS — Pico de 600 ingresos en el mismo segundo, reglas de los 5 presets y rampa de 100 a 900 señales/s (k6)

- **Tipo:** Estrés y concurrencia
- **Fecha de la corrida:** 2026-11-18 · commit `c5861ba`
- **Qué cubre:** La API por HTTP: ingreso, señales de supervisión y lectura del docente. Sin cámara, audio ni web.
- **Entorno:** Entorno aislado en el VPS de producción (Contabo, 6 vCPU, 12 GB): Supabase local, 3 réplicas de la API (1 CPU y 512 MB cada una), Redis y 2 workers de IA de producción. La producción siguió encendida en la misma máquina.
- **Código:** tests/carga/k6/estres.js, tests/carga/completa/sembrar.py
- **Comando:** `docker run grafana/k6:0.57.0 run /k6/estres.js (paso k6-estres de ~/bateria.sh)`
- **Resultado:** medición completa

## Umbrales

| Métrica | Valor | Umbral | Cumple |
|---|---:|---|---|
| `http_req_duration{scenario:pico_ingreso}` | 14,0 s | `p(95)<3000` | no |
| `http_req_failed{scenario:modulos}` | 0.00 % | `rate<0.01` | sí |
| `http_req_failed{scenario:pico_ingreso}` | 0.00 % | `rate<0.01` | sí |
| `modulo_correcto` | 100.00 % | `rate>0.999` | sí |
| `severidad_correcta` | 100.00 % | `rate>0.999` | sí |

## Rampa de señales

| Señales por segundo pedidas | p95 | Errores | Iteraciones |
|---:|---:|---:|---:|
| 100 | 13,6 s | 0.00 % | 0 |
| 200 | 30,1 s | 39.79 % | 0 |
| 350 | 32,2 s | 91.73 % | 0 |
| 500 | 33,9 s | 95.11 % | 0 |
| 700 | 30,0 s | 96.96 % | 0 |
| 900 | 30,1 s | 90.64 % | 0 |

## Archivos de esta carpeta

- `k6-estres-recursos.csv`
- `k6-estres.json`
