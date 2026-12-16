# El borde de producción con k6

- Peticiones: 40174; errores de los visitantes: 0.00 % (umbral < 1 %).
- Comprobaciones de seguridad bajo carga: 330 de 330.

| Métrica | Mediana | p95 | p99 | máx | Umbral | Cumple |
|---|---:|---:|---:|---:|---|---|
| `http_req_duration{scenario:visitantes}` | 859 ms | 3,0 s | 4,3 s | 6,8 s | `p(95)<1000` | no |
| `pagina_completa` | 2,2 s | 5,8 s | 7,3 s | 10,2 s | `p(95)<3000` | no |
| `http_req_duration{scenario:api}` | 43 ms | 539 ms | 819 ms | 2,7 s | `p(95)<500` | no |
