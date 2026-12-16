# Lighthouse sobre producción

| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | FCP | LCP | TBT | CLS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| login | desktop | 84 | 100 | 100 | 58 | 0.6 s | 0.7 s | 350 ms | 0.04 |
| login | mobile | 78 | 100 | 100 | 54 | 2.6 s | 3.0 s | 490 ms | 0.013 |
| portada | desktop | 81 | 100 | 100 | 58 | 0.6 s | 0.7 s | 380 ms | 0 |
| portada | mobile | 65 | 100 | 100 | 58 | 2.5 s | 3.4 s | 780 ms | 0 |
| privacidad | desktop | 99 | 100 | 100 | 54 | 0.6 s | 0.7 s | 0 ms | 0 |
| privacidad | mobile | 91 | 100 | 100 | 54 | 2.5 s | 3.0 s | 20 ms | 0 |
| registro | desktop | 77 | 100 | 100 | 58 | 0.6 s | 0.7 s | 500 ms | 0.039 |
| registro | mobile | 69 | 100 | 100 | 54 | 2.5 s | 3.0 s | 980 ms | 0.013 |

SEO bajo a propósito: la web responde con `X-Robots-Tag: noindex` (una plataforma de exámenes no debe aparecer en buscadores). En móvil Lighthouse simula una red 4G lenta y una CPU 4 veces más lenta.
