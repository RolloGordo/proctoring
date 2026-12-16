# E2E-WEB · Docente y estudiante en navegadores reales

**Tipo:** Extremo a extremo · **Resultado:** FALLA · **Fecha:** 2026-12-14T21:16:38Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** La web en Chromium real (docente y estudiante) contra el entorno aislado; sin la app de escritorio ni cámara física.


















## Cómo se reproduce

```bash
python tests/evidencia.py E2E-WEB --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with playwright python -m pytest e2e/test_e2e_web.py -v -p no:cacheprovider -o addopts= --junitxml=e2e/corridas/E2E-WEB/corrida-02/junit.xml
```

Requiere: entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA y la web de carga (tests/carga/video/web-local.sh).

## Código de la prueba

- `tests/e2e/test_e2e_web.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 15 | 0 | 0 | 15 | 0 | 1.17 s |

### Casos que fallan

- `e2e.test_e2e_web::test_e2e01_docente_inicia_sesion`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e02_docente_crea_examen`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e03_docente_agrega_preguntas`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e03b_resumen_se_actualiza`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e04_estudiante_entra_con_codigo`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e05_consentimiento`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e06_docente_admite_en_vivo`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e07_rinde_y_guarda`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e08_sin_rostro_genera_senal`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e09_docente_ve_alertas`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e10_entrega`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e11_docente_revisa_y_decide`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e12_estudiante_no_entra_al_panel_docente`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e13_tema_oscuro_persiste`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell
- `e2e.test_e2e_web::test_e2e14_cerrar_sesion`: failed on setup with "playwright._impl._errors.Error: BrowserType.launch: Executable doesn't exist at $HOME/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| E2E-01 | `test_e2e01_docente_inicia_sesion` | Autenticación | failed | El docente inicia sesión con correo y contraseña y llega a su panel. |
| E2E-02 | `test_e2e02_docente_crea_examen` | Gestión de exámenes | failed | El docente crea un examen desde el formulario y recibe un código de acceso. |
| E2E-03 | `test_e2e03_docente_agrega_preguntas` | Gestión de exámenes | failed | El docente escribe dos preguntas de opción múltiple en el editor y quedan guardadas. |
| E2E-03b | `test_e2e03b_resumen_se_actualiza` | Gestión de exámenes | failed | Al añadir preguntas a mano, el resumen «N preguntas en el examen · puntos» se actualiza sin recargar la página. |
| E2E-04 | `test_e2e04_estudiante_entra_con_codigo` | Ingreso | failed | El estudiante inicia sesión, escribe el código en minúsculas y con espacios, y llega a la sala de espera. |
| E2E-05 | `test_e2e05_consentimiento` | Consentimiento | failed | «Aceptar y continuar» está deshabilitado hasta marcar el consentimiento; al aceptar, queda en espera del docente. |
| E2E-06 | `test_e2e06_docente_admite_en_vivo` | Sala de espera en vivo | failed | El docente ve al estudiante esperando y lo admite; la pantalla del estudiante cambia sola, sin recargar. |
| E2E-07 | `test_e2e07_rinde_y_guarda` | Rendición | failed | El estudiante ve las preguntas sin la clave, elige respuestas y quedan guardadas en el servidor. |
| E2E-08 | `test_e2e08_sin_rostro_genera_senal` | Supervisión | failed | Con la cámara sin nadie delante, el estudiante ve «No se detecta tu rostro», el examen sigue, y el servidor registra face_absent. |
| E2E-09 | `test_e2e09_docente_ve_alertas` | Alertas en vivo | failed | En «Actividad» el docente ve al estudiante con sus señales de rostro ausente, sin recargar. |
| E2E-10 | `test_e2e10_entrega` | Entrega | failed | El estudiante entrega, confirma, y el servidor registra la entrega con nota. |
| E2E-11 | `test_e2e11_docente_revisa_y_decide` | Revisión y decisión | failed | El docente abre el caso con riesgo, línea de tiempo y evidencia, y registra una decisión con justificación. |
| E2E-12 | `test_e2e12_estudiante_no_entra_al_panel_docente` | Roles | failed | Un estudiante que escribe /docente en la barra no ve el panel del docente. |
| E2E-13 | `test_e2e13_tema_oscuro_persiste` | Interfaz | failed | El botón de tema cambia a oscuro y la elección se mantiene al recargar. |
| E2E-14 | `test_e2e14_cerrar_sesion` | Autenticación | failed | Al cerrar sesión vuelve al inicio y las rutas privadas piden iniciar sesión de nuevo. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`pantallas`](pantallas)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/e2e/corridas/E2E-WEB/corrida-02/`. Duración total de la corrida: 12.9 s; código de salida 1._
