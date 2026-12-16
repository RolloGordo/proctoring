# Revisión del repositorio público (observación del 16/12/2026)

El repositorio `RolloGordo/proctoring` ya es público. El profesor pidió revisar tres cosas: las
58 capturas, la IP del servidor en `SMOKE-PROD/` y el origen de los 138 audios de producción.
Esto es lo que se revisó y lo que se cambió.

## 1. Las 58 capturas

Son las imágenes que estaban en `docs/evidence/` cuando se revisó `main` el 13/12. Desde el PR
#130 viven junto a cada prueba; se miraron una por una.

| Dónde están ahora | Cuántas | Qué muestran | ¿Datos personales o secretos? |
|---|---:|---|---|
| `tests/exploratorias/corridas/EXPLORATORY-AGENTS/corrida-01/` | 17 | Pantallas de la web y de terminal con las reproducciones de los hallazgos de los agentes | No. Cuentas falsas (`student.2.…@pruebas.test`, «Estudiante uno docente_nuevo») en un Supabase **local** (`127.0.0.1:54321`). Los JWT que se ven son las claves de demostración que trae cualquier `supabase start` (`"iss": "supabase-demo"`), públicas en la documentación de Supabase; no sirven contra producción |
| `…/corrida-01/repro/` | 11 | Las mismas reproducciones de terminal en tamaño completo | Igual que la fila anterior |
| `tests/carga/corridas/LOAD/corrida-01/` | 29 | Paneles de Locust, consola, uso de CPU por contenedor, gráficos y dos capturas del código del escenario | No. Nombres de operaciones y métricas; el prompt `ubuntu@vps` no identifica la máquina |
| `tests/carga/corridas/STRESS-STEPS/corrida-0N/` | 1 (+1 nueva) | Gráfico de latencia y CPU por escalón | No |

Otras imágenes del repositorio, revisadas también: las de `BLACK-BOX-WEB` (API en memoria, datos
inventados), `E2E-WEB` (Supabase local, cuentas `@pruebas.test`), `SMOKE-PROD` (la portada de
producción; el único correo visible es el de contacto institucional que la propia página publica)
y `docs/evidencias/semana-06/hector` (examen de prueba, código de estudiante `00000000`).

**Resultado:** ninguna captura muestra a una persona real, un rostro, un correo personal ni una
clave de producción. No hubo que borrar ninguna.

## 2. La IP del servidor

Estaba escrita en 5 archivos de código y documentación y en los logs de las 4 corridas de
`SMOKE-PROD` (en el alias `web.<ip-con-guiones>.sslip.io` que la prueba de humo visitaba).

- El código ya no la escribe: `tests/humo/test_humo.py`, `tests/evidencias/ev_humo.py` y
  `tests/carga/k6/borde_remoto.sh` la sacan del DNS de `proctoring-upao.me` (o de la variable
  `PROCTORING_VPS_IP`).
- La prueba de humo deja de visitar el alias `sslip.io`; prueba los dos dominios reales.
- El alias se quitó de la CSP de la web (`apps/web/deploy/cabeceras.conf`) y de una prueba unitaria.
- Las guías `docs/guias/servidor-contabo.md` y `web-en-contabo.md` dicen `<IP del VPS>`.
- El anonimizador de la evidencia (`tests/evidencia.py`) ahora también reemplaza la IP y el alias
  por `[IP del VPS]` y `[alias del VPS]`, y se aplicó a todas las corridas ya guardadas.

`git grep` ya no la encuentra en el árbol. Sigue en el **historial** de git; no se reescribió
porque la IP no es un secreto: es el registro A público de `proctoring-upao.me` y
`proctoring-upao.app`, y cualquiera la obtiene con `nslookup`. Lo que la protege es que el panel
de Dokploy (3000), Redis (6379), la API directa (8000) y Postgres (5432) no responden desde fuera,
lo que comprueba la prueba de humo HU-16 en cada corrida.

## 3. Los 138 audios de producción

`tests/ia/corridas/AI-VOICE-QUEUE/corrida-01/prod-audio.json` resume **138 análisis de voz** que
el worker de IA hizo en producción entre el 04/11 y el 18/11/2026 (5 + 96 + 6 + 16 + 15).

- **Qué se publica:** solo cinco filas con día, cantidad y percentiles p50/p95 del tiempo entre el
  evento y el análisis. Ningún audio, transcripción, nombre, correo ni identificador.
- **De dónde salen:** de exámenes de prueba que creó el propio equipo en producción («Testeo sem11»,
  «Gestión de proyectos», «Testeo semana10 recursos locales», «Prueba nuevo dominio»). En total, en
  la base hay 206 análisis de voz de **4 cuentas de estudiante**, ninguna con correo `@upao.edu.pe`.
- **Los audios mismos** están en el bucket privado `audio-segments` de Supabase, que solo se lee con
  URL firmada; no están en el repositorio.
- **Pendiente de confirmar por el equipo:** que las 4 cuentas son de integrantes y que quienes
  hablaron dieron su consentimiento. Si alguna fuera de un compañero ajeno al equipo, borrar sus
  audios del bucket (las cifras agregadas pueden quedarse: no lo identifican).

Los audios con los que se midió el WER (`services/ai/datasets/*_own`) son grabaciones de los
integrantes con identificador seudónimo (`P01`, `P02`…) y tampoco están en git: solo su manifiesto.

## 4. Otros cambios de la misma revisión

- `docs/como-ver-los-avances.md` tenía el correo personal de un integrante; se cambió por un marcador.
- Se añadieron las licencias: código MIT (`LICENSE`) y datos y documentación CC BY 4.0
  (`LICENSE-DATA.md`).
