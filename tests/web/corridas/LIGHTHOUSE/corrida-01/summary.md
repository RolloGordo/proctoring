# LIGHTHOUSE — Lighthouse sobre las páginas públicas de producción, en escritorio y móvil

- **Tipo:** Rendimiento y accesibilidad de la web

**Qué cubre:** La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen.
















- **Fecha de la corrida:** 2026-12-11 · commit `a1aebb1`
- **Qué cubre:** La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen ni a las pantallas con sesión.
- **Entorno:** Producción (https://proctoring-upao.me), Lighthouse 12.6.1 con Chrome sin interfaz, desde un PC con Windows 11.
- **Código:** tests/web/lighthouse.sh
- **Comando:** `bash tests/web/lighthouse.sh <salida>`
- **Resultado:** medición completa

## Puntajes y métricas

| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | FCP | LCP | TBT | CLS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| login | desktop | 83 | 100 | 100 | 58 | 0.6 s | 0.7 s | 350 ms | 0.04 |
| login | mobile | 74 | 100 | 100 | 54 | 2.5 s | 3.0 s | 650 ms | 0.013 |
| portada | desktop | 76 | 100 | 100 | 58 | 0.6 s | 0.7 s | 420 ms | 0 |
| portada | mobile | 63 | 100 | 100 | 58 | 2.5 s | 3.5 s | 890 ms | 0 |
| privacidad | desktop | 99 | 100 | 100 | 54 | 0.6 s | 0.7 s | 0 ms | 0 |
| privacidad | mobile | 91 | 100 | 100 | 54 | 2.5 s | 3.0 s | 40 ms | 0 |
| registro | desktop | 77 | 100 | 100 | 58 | 0.6 s | 0.7 s | 510 ms | 0.039 |
| registro | mobile | 66 | 100 | 100 | 54 | 2.5 s | 3.0 s | 1,180 ms | 0.013 |

**SEO bajo a propósito:** la web responde con `X-Robots-Tag: noindex` (endurecimiento del 18/11): una plataforma de exámenes no tiene por qué aparecer en buscadores. Lighthouse lo cuenta como fallo, igual que `robots.txt`, que devuelve la página de la aplicación.

Métricas: FCP (primer contenido), LCP (contenido más grande), TBT (tiempo bloqueado) y CLS (desplazamiento del diseño). En móvil Lighthouse simula una red 4G lenta y una CPU 4 veces más lenta.

## Archivos de esta carpeta

- `lh-login-desktop.json`
- `lh-login-mobile.json`
- `lh-portada-desktop.json`
- `lh-portada-mobile.json`
- `lh-privacidad-desktop.json`
- `lh-privacidad-mobile.json`
- `lh-registro-desktop.json`
- `lh-registro-mobile.json`
