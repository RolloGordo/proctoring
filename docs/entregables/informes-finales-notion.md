# Contenido para la página «Informes Finales» de Notion

Cada sección corresponde a un desplegable de la página. Los enlaces apuntan a la rama `main` de
GitHub: funcionan cuando `develop` se fusione a `main`.

---

## Correcciones a las observaciones del docente (13/12 y 16/12/2026)

Pegar este bloque al inicio de la página, para que quede registro de qué se corrigió y dónde está la
evidencia. Cada cifra se volvió a sacar del archivo que se indica.

| # | Observación | Antes decía | Corregido | Evidencia |
|---|---|---|---|---|
| 1 | Alertas perdidas del Realtime con 300 estudiantes | (otra cifra) | **1 de 2 458** alertas perdidas | `tests/carga/corridas/REALTIME/corrida-01/realtime-300.json` |
| 2 | Operaciones bajo 500 ms con 300 estudiantes | (otra cifra) | **8 de 11** operaciones con p95 < 500 ms (las 3 que no: entrega 810 ms, guardar respuestas 680 ms, preguntas 520 ms) | `tests/carga/corridas/LOAD/corrida-01/simultaneo-300_stats.csv` |
| 3 | Ancho de banda por estudiante | «< 35 kbps» | **de 45 a 65 kbps** por estudiante mientras el servidor no está saturado (1 a 30 estudiantes, dos corridas) | `tests/carga/corridas/STRESS-STEPS/corrida-01/metrics.json` y `corrida-02/metrics.json`, clave `ancho_de_banda` |
| 4 | «Accuracy superior al 88 %» | accuracy > 88 % | **Se retira.** No hay medición que la respalde | — |
| 5 | WER de la transcripción | 16,04 % | **42,00 % con N = 28** (faster-whisper `small`, audios propios y MediaSpeech). El 16,04 % era de solo 8 audios de MediaSpeech | `tests/ia/corridas/AI-MODELS/corrida-01/asr-comparison.json`, `candidates.faster-whisper-small.combined_summary` |
| 6 | Corridas repetidas que no aparecían | — | Están en `main` desde el PR de release que sigue al #130: cada prueba en `tests/<tipo>/corridas/<ID>/corrida-NN/`, con el índice en `docs/evidence/README.md`. Son las que cita el artículo | https://github.com/RolloGordo/proctoring/blob/main/docs/evidence/README.md |
| 7 | Licencias | sin licencia | Código **MIT** (`LICENSE`); datos y documentación **CC BY 4.0** (`LICENSE-DATA.md`) | https://github.com/RolloGordo/proctoring/blob/main/LICENSE |
| 8 | Revisión antes de hacer público el repositorio | — | Capturas revisadas una por una (ninguna con personas reales ni claves de producción); la IP del servidor ya no está en código ni logs; origen de los 138 audios documentado | https://github.com/RolloGordo/proctoring/blob/main/docs/entregables/revision-publicacion.md |
| 9 | Evidencia de eficacia de detección | sin medir | **Medida con el código y los umbrales de producción, 3 corridas cada una.** Identidad: accuracy 99,07 %, FPR 1,82 % (6 000 pares de LFW). Foco de ventana: 100 %, FPR 0 % (64 ensayos en la app real). Mirada: 75,47 %, FPR 3,78 % (4 650 fotos de Pointing'04; no cumple porque no mide la inclinación de la cabeza; con giro horizontal, 86,06 %). Consulta a IA por voz: **no cumple**, porque el detector de voz sintética está apagado en producción y la alerta no puede dispararse; la similitud con el enunciado no da falsos positivos pero reconoce solo la mitad de las lecturas. Resultado: OE1 se cumple en 2 de 4 módulos | https://github.com/RolloGordo/proctoring/tree/main/tests/eficacia |

---

## Informe Técnico

- Subir el Word actualizado: `informe-seccion5-resultados.docx` (sección 5, Resultados), que ya no lleva
  discusión, solo los resultados de las corridas con enlaces a su código y sus logs.
  - En GitHub: https://github.com/RolloGordo/proctoring/blob/main/docs/informe-seccion5-resultados.md

## Enlaces (Back/Front/Github)

| Qué | Enlace |
|---|---|
| Repositorio (código, pruebas y evidencia) | https://github.com/RolloGordo/proctoring |
| Front-end: web del docente y del examen | https://proctoring-upao.me |
| Back-end: API | https://api.proctoring-upao.me/health |
| Front-end (dominio alterno; la red de la UPAO lo bloquea) | https://proctoring-upao.app |
| App de escritorio del estudiante (instalador 1.2.0) | https://github.com/RolloGordo/proctoring/releases/latest |

## Project Charter / Grooming (5-9)

**No copiar ni mover el contenido** (pedido del docente, 13/12: «debe estar ahí la evidencia de que no ha
sido alterado»). Solo pegar los enlaces a las páginas que ya existen en Notion:

- Project Charter: enlace a la página «Project Charter - Sistema Proctoring» (versión 1.0, 22/09/2026).
- Grooming de la semana 5: enlace a la ceremonia de la semana 5 («Iteration 1») en «Ceremonias».
- Grooming de la semana 9: enlace a la ceremonia de la semana 9 («Iteration 1» del Sprint 2) en «Ceremonias».
- Backlog: enlace a la página «Backlog - Sistema Proctoring».

## Código fuente (.zip) / Datasets

### Front-end y Back-end

- Código completo en un .zip (web, app de escritorio, API, servicio de IA, pruebas):
  https://github.com/RolloGordo/proctoring/archive/refs/heads/main.zip
- Versión etiquetada de la app de escritorio: https://github.com/RolloGordo/proctoring/archive/refs/tags/v1.2.0.zip

### Datasets

Los datasets pesan menos de 100 MB: están en el repositorio, sin Drive.
https://github.com/RolloGordo/proctoring/tree/main/services/ai/datasets (manifiestos y procedencia de cada
audio; `controls/` y `sp007_own/` tienen su README).

## Manuales

- **Manual de usuario:** *pendiente; no existe todavía en el repositorio.*
- **Manual de despliegue y/o instalación:**
  - Despliegue paso a paso: https://github.com/RolloGordo/proctoring/blob/main/docs/guias/desplegar-paso-a-paso.md
  - Despliegue y app de escritorio: https://github.com/RolloGordo/proctoring/blob/main/docs/guias/despliegue-y-escritorio.md
  - Entorno local: https://github.com/RolloGordo/proctoring/blob/main/README.md

## Pruebas

Cada prueba tiene su carpeta en GitHub con el código, un README que explica qué prueba y cómo se
corre, y **todas sus corridas con sus logs** (`corridas/<ID>/corrida-NN/`). El README de cada prueba
resume las corridas: cuáles valen, cuáles no y por qué, y el resultado de todas juntas. Índice general:
https://github.com/RolloGordo/proctoring/blob/main/docs/evidence/README.md

| Desplegable | Carpeta en GitHub | Corridas | Resultado consolidado |
|---|---|---|---|
| Funcional | https://github.com/RolloGordo/proctoring/tree/main/tests/funcional (+ el Excel de la matriz) | 3 válidas | 28 de 28 casos en todas |
| Unitaria | https://github.com/RolloGordo/proctoring/tree/main/tests/unitarias | 3 por componente | ningún caso falló (API 1.182, IA 229, web 390, escritorio 65, autoescalador 7) |
| Caja Negra | https://github.com/RolloGordo/proctoring/tree/main/tests/caja_negra | interfaz (Playwright) 3 válidas; API 3 válidas + 2 inválidas | interfaz 25 de 25 con una captura por caso; API 105 de 105 |
| Caja Blanca | https://github.com/RolloGordo/proctoring/tree/main/tests/caja_blanca | 3 válidas | 83 de 83; cobertura del dominio 96 %, mutación 97,9 % (en `tests/calidad`) |
| Carga | https://github.com/RolloGordo/proctoring/tree/main/tests/carga | estrés 1→300 (2 corridas), punto de quiebre (1 válida + 1 inválida), disponibilidad (10 repeticiones), k6, Locust | **cae con 1.500 estudiantes** solo HTTP (el autoescalador sube de 2 a 5 réplicas desde 480); con todo encendido la voz cumple < 10 s hasta 5 estudiantes y la CPU se satura desde 30; MTTR 1,4 s por réplica |
| Humo | https://github.com/RolloGordo/proctoring/tree/main/tests/humo | 4 válidas | 33 de 33; dos corridas detectaron una caída real de Supabase (526) |
| Integración | https://github.com/RolloGordo/proctoring/tree/main/tests/integracion | 3 válidas | 18 de 18 |
| Eficacia de detección | https://github.com/RolloGordo/proctoring/tree/main/tests/eficacia | 3 válidas por módulo | identidad 99,07 %; foco 100 %; mirada 75,47 %; voz: alerta apagada en producción (ver fila 9 de correcciones) |
| Agentes | https://github.com/RolloGordo/proctoring/tree/main/tests/exploratorias | 1 | 24 hallazgos: 22 corregidos, 2 mitigados |
| Extremo a extremo | https://github.com/RolloGordo/proctoring/tree/main/tests/e2e | 3 válidas + 4 inválidas | 15 de 15 |
| Resultados y discusión | Resultados: informe técnico (arriba). Discusión: va en el **Informe Capstone** (abajo). | | |

Seguridad (no tiene desplegable propio; puede ir en «Caja Negra» o en uno nuevo):
https://github.com/RolloGordo/proctoring/tree/main/tests/seguridad: 4 válidas + 2 inválidas, 41 de 41.

Web vista por el usuario (Lighthouse): https://github.com/RolloGordo/proctoring/tree/main/tests/web

## Informe Capstone

- **Discusión de resultados** (el docente pidió que vaya aquí y no en el informe técnico): subir
  `informe-capstone-discusion.docx`. Contiene los resultados frente a los objetivos SMART, la comparación
  con otros trabajos, las conclusiones, las recomendaciones y las referencias.
  - En GitHub: https://github.com/RolloGordo/proctoring/blob/main/docs/informe-capstone-discusion.md
- Control de avances (CA-#, Final) y Anexos: los del entregable de la semana 6, actualizados por el equipo.

## Actas de aceptación

Actas que ya existen (`Downloads/informes-pruebas/v2/actas`):

- Proyecto: «Acta de conformidad de proyecto».
- Indicadores: «Acta de conformidad de indicadores».
- Documentos (Project Charter, manuales, pruebas): «Acta de Conformidad de documentos».

## Videos

- Comercial y Funcional: los graba el equipo.
