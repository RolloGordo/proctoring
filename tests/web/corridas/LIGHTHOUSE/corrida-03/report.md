# Lighthouse sobre producción

| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | FCP | LCP | TBT | CLS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| login | desktop | 82 | 100 | 100 | 58 | 0.7 s | 0.8 s | 350 ms | 0.04 |
| login | mobile | 77 | 100 | 100 | 54 | 2.6 s | 3.0 s | 530 ms | 0.013 |
| portada | desktop | 83 | 100 | 100 | 58 | 0.6 s | 0.7 s | 360 ms | 0 |
| portada | mobile | 67 | 100 | 100 | 58 | 2.6 s | 3.6 s | 740 ms | 0 |
| privacidad | desktop | 99 | 100 | 100 | 54 | 0.6 s | 0.7 s | 0 ms | 0 |
| privacidad | mobile | 91 | 100 | 100 | 54 | 2.5 s | 3.0 s | 20 ms | 0 |
| registro | desktop | 79 | 100 | 100 | 58 | 0.6 s | 0.7 s | 460 ms | 0.039 |
| registro | mobile | 66 | 100 | 100 | 54 | 2.5 s | 3.0 s | 950 ms | 0.013 |

SEO bajo a propósito: la web responde con `X-Robots-Tag: noindex` (una plataforma de exámenes no debe aparecer en buscadores). En móvil Lighthouse simula una red 4G lenta y una CPU 4 veces más lenta.
