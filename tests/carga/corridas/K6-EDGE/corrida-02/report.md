# El borde de producción con k6

- Peticiones: 36694; errores de los visitantes: 0.00 % (umbral < 1 %).
- Comprobaciones de seguridad bajo carga: 288 de 288.

| Métrica | Mediana | p95 | p99 | máx | Umbral | Cumple |
|---|---:|---:|---:|---:|---|---|
| `http_req_duration{scenario:visitantes}` | 1,1 s | 3,9 s | 6,7 s | 14,4 s | `p(95)<1000` | no |
| `pagina_completa` | 3,0 s | 7,6 s | 10,7 s | 18,2 s | `p(95)<3000` | no |
| `http_req_duration{scenario:api}` | 85 ms | 789 ms | 1,3 s | 5,6 s | `p(95)<500` | no |
