# K6-EDGE — El borde de producción con 250 visitantes, 60 peticiones/s a la API y las defensas bajo carga (k6)

- **Tipo:** Carga sobre producción (solo lectura)

**Qué cubre:** Solo lectura de producción: la página con sus recursos, `/health`, CORS y las defensas (413, 404, 401, cabeceras). No crea datos ni entra al examen.

















- **Fecha de la corrida:** 2026-12-11 · commit `a1aebb1`
- **Qué cubre:** Solo lectura de producción: la página con todos sus recursos, `/health` de la API, el preflight de CORS y las defensas (413, 404 de archivos sensibles, 401 con token falso, cabeceras). No crea cuentas ni datos y no entra al examen.
- **Entorno:** Producción por su dominio real (TLS, Traefik, nginx); k6 corrió en el mismo VPS, en 1 CPU propia.
- **Código:** tests/carga/k6/borde.js
- **Comando:** `docker run --rm --network host grafana/k6:0.57.0 run -e WEB=https://proctoring-upao.me -e API=https://api.proctoring-upao.me /k6/borde.js`
- **Resultado:** 40.668 peticiones, 0 errores; 2 de 5 umbrales de latencia no se cumplen

## Latencia

| Métrica | avg | Mediana | p95 | p99 | máx | Umbral | Cumple |
|---|---:|---:|---:|---:|---:|---|---|
| `http_req_duration{scenario:visitantes}` | 1,2 s | 935 ms | 3,3 s | 5,1 s | 11,8 s | `p(95)<1000` | no |
| `pagina_completa` | 2,7 s | 2,4 s | 6,5 s | 8,7 s | 14,4 s | `p(95)<3000` | no |
| `http_req_duration{scenario:api}` | 55 ms | 28 ms | 186 ms | 423 ms | 1,4 s | `p(95)<500` | sí |

- Errores de los visitantes: 0,00 % (umbral < 1 %).
- Comprobaciones de seguridad bajo carga: 348 de 348.

Comparado con el 18/11 (mismo script contra proctoring-upao.app), la página completa bajó de 11,8 s a 6,5 s de p95, pero sigue por encima de los 3 s pedidos: 250 navegadores sin caché descargando todos los recursos a la vez saturan el ancho de banda del VPS.

## Archivos de esta carpeta

- `k6-borde.json`
