# Contenido para la página «Informes Finales» de Notion

Cada sección corresponde a un desplegable de la página. Los enlaces apuntan a la rama `main` de
GitHub: funcionan cuando `develop` se fusione a `main`.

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
