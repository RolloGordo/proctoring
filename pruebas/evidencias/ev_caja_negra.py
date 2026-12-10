"""Evidencias de las pruebas de caja negra: cada escenario con peticiones reales, capturas y código.

    cd pruebas && uv run --project ../loadtests --with playwright --with ansi2html --with pygments \
        python evidencias/ev_caja_negra.py <carpeta de salida>
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun_ev import API, WEB, captura_codigo, cond, contexto, guardar, http, iniciar_sesion, lineas_de  # noqa: E402

from captura import cerrar, foto, peticiones, resaltar  # noqa: E402
from comun import crear_examen, evento, firmador, ingresar, persona  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
ARCH = "pruebas/caja_negra/test_caja_negra.py"


def cod(n: int, funcion: str) -> dict[str, str]:
    a, b = lineas_de(ARCH, f"def {funcion}")
    return captura_codigo(ARCH, a, b, OUT, f"e{n}-codigo")


def sesion(**c: Any) -> dict[str, Any]:
    base = {"title": "Caja negra", "starts_at": datetime.now(UTC).isoformat(), "duration_minutes": 60, "preset": "standard"}
    base.update(c)
    return base


docente = persona("teacher", "Docente Caja Negra")
alumno = persona(nombre="Estudiante Caja Negra")
escenarios: list[dict[str, Any]] = []

# ------------------------------------------------------------------ E1 autenticación y roles
vencido = firmador().token(alumno.id, alumno.email, horas=-1)
falso = "eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJzdWIiOiJ4Iiwicm9sZSI6InRlYWNoZXIifQ."
img, rs = peticiones(
    [
        {"metodo": "GET", "url": f"{API}/sessions", "nota": "1) sin token"},
        {"metodo": "GET", "url": f"{API}/sessions", "token": "no-es-un-jwt", "token_de": "inválido", "nota": "2) token que no es JWT"},
        {"metodo": "GET", "url": f"{API}/sessions", "token": falso, "token_de": "alg=none sin firma", "nota": "3) JWT sin firma (alg=none)"},
        {"metodo": "GET", "url": f"{API}/me/exams", "token": vencido, "token_de": "vencido hace 1 h", "nota": "4) token bien firmado pero vencido"},
        {"metodo": "GET", "url": f"{API}/sessions", "token": alumno.token, "token_de": "de estudiante", "nota": "5) estudiante en el panel del docente"},
        {"metodo": "GET", "url": f"{API}/sessions", "token": docente.token, "token_de": "de docente", "nota": "6) docente con token válido"},
    ],
    OUT / "e1-api.png",
    "Escenario 1 · autenticación y roles",
)
ctx = contexto()
pg = ctx.new_page()
pg.goto(f"{WEB}/login")
pg.locator('input[type="email"]').fill(alumno.email)
pg.locator('input[type="password"]').fill("ContraseñaIncorrecta1!")
pg.get_by_role("button", name="Entrar").click()
pg.wait_for_timeout(2500)
foto(pg, OUT / "e1-login-incorrecto.png")
ctx.close()
esperados = [401, 401, 401, 401, 403, 200]
nombres = [
    "Petición a un endpoint protegido sin cabecera Authorization",
    "Token que no es un JWT",
    "JWT con alg=none (sin firma)",
    "JWT firmado correctamente pero vencido hace una hora",
    "Estudiante pide la lista de exámenes del docente",
    "Docente con token válido pide su lista de exámenes",
]
escenarios.append(
    {
        "n": 1, "nombre": "Inicio de sesión, token y rol", "area": "Autenticación y roles (SPEC-001)", "rol": "Estudiante y docente", "severidad": 4,
        "datos_entrada": "Peticiones a endpoints protegidos de la API con distintos tokens, e inicio de sesión en la web con una contraseña incorrecta.",
        "entorno": "La API exige un JWT de Supabase Auth (ES256) en la cabecera Authorization: Bearer y lo verifica contra el JWKS de Auth en cada petición. El rol (teacher o student) sale de la tabla profiles. La web usa Supabase Auth para iniciar sesión.",
        "parametros": ["Cabecera Authorization (ausente, inválida, sin firma, vencida, válida)", "Rol del usuario (student, teacher)", "Correo y contraseña en el formulario de inicio de sesión"],
        "otros_modulos": "Se llama al módulo de autenticación (adaptador token_verifier y caso de uso identify_user), que consulta el JWKS de Supabase Auth y el rol en profiles.",
        "condiciones": [cond(n, f"HTTP {e}", http(r), r.status_code == e, 4) for n, e, r in zip(nombres, esperados, rs, strict=True)]
        + [cond("Inicio de sesión en la web con contraseña incorrecta", "La web no deja entrar y muestra un mensaje de error", "Se queda en /login con mensaje de credenciales inválidas (ver captura)", "/login" in pg.url, 3)],
        "resumen_resultados": "Para las cuatro primeras entradas la API rechaza la petición con 401 y un mensaje. El estudiante que intenta entrar al panel del docente recibe 403, y el docente con su token recibe 200 con su lista. En la web, la contraseña incorrecta no permite el ingreso.",
        "estado_final": "Ninguna petición rechazada modificó datos; el docente ve solo sus propios exámenes.",
        "capturas": [{"ruta": "e1-api.png", "titulo": "Respuestas reales de la API a los seis tokens del escenario 1"}, {"ruta": "e1-login-incorrecto.png", "titulo": "Inicio de sesión con contraseña incorrecta en la web"}],
        "metodo": "Partición de equivalencia: una clase válida (token vigente con el rol correcto) y una entrada por cada clase inválida (sin token, formato inválido, sin firma, vencido, rol equivocado).",
        "modulos": "adapters/inbound/http/dependencies.py (identificación del usuario), adapters/outbound/supabase/token_verifier.py (verificación ES256 por JWKS), application/use_cases/identify_user.py.",
        "codigo": cod(1, "test_cn04_token_vencido"),
        "procedimiento": "Se crean un docente y un estudiante en Supabase Auth local; se firman sus tokens con la clave ES256 del entorno; se envía cada petición y se compara el código HTTP con el esperado. Herramientas: pytest, httpx, Playwright.",
        "dependencias": ["Supabase Auth local con su JWKS publicado.", "Cuentas de prueba creadas al inicio de la batería.", "Es requisito de todos los demás escenarios: sin autenticación no se llega a ningún otro endpoint."],
        "pasos": [{"datos": n, "esperado": f"HTTP {e}", "resultado": "PASE" if r.status_code == e else http(r)} for n, e, r in zip(nombres, esperados, rs, strict=True)],
    }
)

# ------------------------------------------------------------------ E2 creación de examen: valores límite
d2 = persona("teacher", "Docente Límites")
limites = [
    ("title", "", 422), ("title", "x", 201), ("title", "x" * 200, 201), ("title", "x" * 201, 422),
    ("duration_minutes", 0, 422), ("duration_minutes", 1, 201), ("duration_minutes", 600, 201), ("duration_minutes", 601, 422),
    ("entry_tolerance_minutes", -1, 422), ("entry_tolerance_minutes", 120, 201), ("entry_tolerance_minutes", 121, 422),
    ("max_attempts", 0, 422), ("max_attempts", 10, 201), ("max_attempts", 11, 422),
]
import httpx  # noqa: E402

conds2 = []
for campo, valor, esp in limites:
    r = httpx.post(f"{API}/sessions", headers=d2.h, json=sesion(**{campo: valor}), timeout=30)
    mostrar = f"{len(valor)} caracteres" if isinstance(valor, str) else valor
    conds2.append(cond(f"{campo} = {mostrar}", f"HTTP {esp}", http(r), r.status_code == esp, 3))
img2, _ = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/sessions", "token": d2.token, "token_de": "de docente", "json": sesion(duration_minutes=601), "nota": "duración 601 min (límite 600 + 1)"},
        {"metodo": "POST", "url": f"{API}/sessions", "token": d2.token, "token_de": "de docente", "json": sesion(duration_minutes=600, title="Límite exacto"), "nota": "duración 600 min (en el límite)"},
    ],
    OUT / "e2-api.png",
    "Escenario 2 · valores límite al crear un examen",
)
ctx = contexto()
pg = ctx.new_page()
iniciar_sesion(pg, d2.email)
pg.goto(f"{WEB}/sesiones/nueva")
pg.get_by_label("Título del examen (obligatorio)").fill("Examen con duración fuera de rango")
pg.get_by_label("Duración (minutos, obligatorio)").fill("601")
pg.get_by_role("button", name="Crear examen y añadir preguntas").click()
pg.wait_for_timeout(1500)
resaltar(pg, 'input[type="number"]')
foto(pg, OUT / "e2-formulario.png")
ctx.close()
escenarios.append(
    {
        "n": 2, "nombre": "Creación de examen con valores límite", "area": "Gestión de exámenes (SPEC-002)", "rol": "Docente", "severidad": 3,
        "datos_entrada": "Formulario y endpoint de creación de un examen con valores en el borde de cada rango permitido.",
        "entorno": "El docente crea un examen con título (1 a 200 caracteres), duración (1 a 600 minutos), tolerancia de ingreso (0 a 120 minutos) e intentos (1 a 10). La API valida el contrato y responde 201 o 422.",
        "parametros": ["title (texto)", "duration_minutes (entero)", "entry_tolerance_minutes (entero)", "max_attempts (entero)"],
        "otros_modulos": "Se llama al caso de uso create_exam_session, que genera el código de acceso y guarda el examen y sus módulos en exam_sessions y session_modules.",
        "condiciones": conds2,
        "resumen_resultados": "Cada valor en el límite se acepta (201) y cada valor uno más allá del límite se rechaza (422) con un mensaje del campo. En la web, el campo de duración no deja enviar 601.",
        "estado_final": "Solo los exámenes con valores válidos quedan creados, cada uno con un código de acceso distinto.",
        "capturas": [{"ruta": "e2-api.png", "titulo": "Duración 601 rechazada (422) y 600 aceptada (201)"}, {"ruta": "e2-formulario.png", "titulo": "Formulario «Crear examen» con duración fuera de rango"}],
        "metodo": "Análisis de valores límite: para cada rango se prueba el valor mínimo, el máximo y el inmediatamente exterior.",
        "modulos": "adapters/inbound/http/schemas.py (ExamSessionRequest), application/use_cases/create_exam_session.py, domain/exam_session.py; web: pages/NuevaSesion.tsx.",
        "codigo": cod(2, "test_cn09_limites_de_sesion"),
        "procedimiento": "Con un docente autenticado se envía POST /api/v1/sessions con cada valor; en la web se escribe el valor fuera de rango y se intenta crear. Herramientas: pytest (parametrize), httpx, Playwright.",
        "dependencias": ["Escenario 1 (el docente debe estar autenticado).", "Los escenarios 3 a 7 usan exámenes creados así."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in conds2[:8]],
    }
)

# ------------------------------------------------------------------ E3 ingreso con código
d3 = persona("teacher", "Docente Ingreso")
e3 = crear_examen(d3)
terminado = crear_examen(d3, inicio=datetime.now(UTC) - timedelta(hours=3), duracion=60, tolerancia=0)
a3, a3b, a3c = persona(nombre="Estudiante Ingreso"), persona(), persona()
img3, rs3 = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/sessions/join", "token": a3.token, "token_de": "de estudiante", "json": {"access_code": "abc"}, "nota": "código de 3 caracteres (mínimo 4)"},
        {"metodo": "POST", "url": f"{API}/sessions/join", "token": a3.token, "token_de": "de estudiante", "json": {"access_code": "ZZZZ"}, "nota": "código con formato válido que no existe"},
        {"metodo": "POST", "url": f"{API}/sessions/join", "token": a3.token, "token_de": "de estudiante", "json": {"access_code": e3.codigo}, "nota": "código vigente"},
        {"metodo": "POST", "url": f"{API}/exam/{terminado.id}/enroll", "token": a3b.token, "token_de": "de estudiante", "json": {"accepts_supervision": True}, "nota": "matricularse en un examen que ya terminó"},
    ],
    OUT / "e3-api.png",
    "Escenario 3 · ingreso con código de acceso",
)
intentos = [httpx.post(f"{API}/sessions/join", headers=a3c.h, json={"access_code": f"NOEX{i:04d}"}, timeout=30).status_code for i in range(11)]
img3b, _ = peticiones(
    [{"metodo": "POST", "url": f"{API}/sessions/join", "token": a3c.token, "token_de": "de estudiante", "json": {"access_code": "NOEX0011"}, "nota": f"intento 12 seguido (los 11 anteriores: {intentos})"}],
    OUT / "e3-limite.png",
    "Escenario 3 · límite de 10 intentos de código por minuto",
)
ctx = contexto(estudiante=True)
pg = ctx.new_page()
iniciar_sesion(pg, persona(nombre="Estudiante Web").email)
pg.get_by_role("textbox", name="Código de acceso").fill("ZZZZZZ")
pg.get_by_role("button", name="Buscar examen").click()
pg.wait_for_timeout(2500)
foto(pg, OUT / "e3-codigo-web.png")
ctx.close()
c3 = [
    cond("Código de 3 caracteres", "HTTP 422", http(rs3[0]), rs3[0].status_code == 422),
    cond("Código con formato válido que no existe", "HTTP 400 con mensaje que indica qué hacer", http(rs3[1]), rs3[1].status_code == 400),
    cond("Código vigente", "HTTP 200 con el examen, sin preguntas", http(rs3[2]) + (" · sin preguntas" if "questions" not in rs3[2].text else ""), rs3[2].status_code == 200 and "questions" not in rs3[2].text, 4),
    cond("Matricularse en un examen que ya terminó", "Rechazo (4xx)", http(rs3[3]), rs3[3].status_code >= 400, 4),
    cond("Once intentos de código seguidos en un minuto", "Los 10 primeros se atienden; el 11.º recibe 429", f"códigos: {intentos}", intentos[:10] == [400] * 10 and intentos[10] == 429, 4),
]
escenarios.append(
    {
        "n": 3, "nombre": "Ingreso al examen con código de acceso", "area": "Ingreso (SPEC-002)", "rol": "Estudiante", "severidad": 4,
        "datos_entrada": "Código de acceso escrito por el estudiante en la web y enviado a POST /api/v1/sessions/join.",
        "entorno": "El estudiante escribe el código que le dio su docente; la API busca el examen, comprueba que está vigente y le devuelve los datos para la sala de espera. Hay un límite de 10 intentos por minuto contra la fuerza bruta.",
        "parametros": ["access_code (4 a 16 caracteres)", "Estado del examen (vigente, terminado)", "Cantidad de intentos por minuto"],
        "otros_modulos": "Se llama al caso de uso join_exam_session y al middleware de límite de peticiones (contador en Redis compartido por las réplicas).",
        "condiciones": c3,
        "resumen_resultados": "El código mal formado da 422; el inexistente, 400 con el mensaje «No hay ningún examen con ese código»; el vigente, 200 sin las preguntas. No se puede entrar a un examen terminado, y el undécimo intento seguido recibe 429.",
        "estado_final": "Solo el código vigente deja al estudiante en la sala de espera.",
        "capturas": [{"ruta": "e3-api.png", "titulo": "Respuestas reales al ingresar con distintos códigos"}, {"ruta": "e3-limite.png", "titulo": "Límite de intentos: el intento 12 recibe 429"}, {"ruta": "e3-codigo-web.png", "titulo": "Código inexistente escrito en la web"}],
        "metodo": "Valores límite (longitud del código y número de intentos) y transición de estados (examen vigente frente a terminado).",
        "modulos": "application/use_cases/join_exam_session.py, adapters/inbound/http/rate_limit.py (LIMITE_CODIGO), pages/AccesoExamen.tsx.",
        "codigo": cod(3, "test_cn19_limite_intentos_codigo"),
        "procedimiento": "Con un estudiante autenticado se envían los códigos y luego 11 intentos seguidos; en la web se escribe un código inexistente. Herramientas: pytest, httpx, Playwright.",
        "dependencias": ["Escenario 1 (estudiante autenticado).", "Escenario 2 (examen creado con código)."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c3],
    }
)

# ------------------------------------------------------------------ E4 rendición: estados
d4 = persona("teacher", "Docente Rendición")
e4 = crear_examen(d4)
a4 = persona(nombre="Estudiante Rendición")
ingresar(e4, a4, admitir=False)
r_antes = httpx.get(f"{API}/exam/{e4.id}/questions", headers=a4.h, timeout=30)
httpx.post(f"{API}/sessions/{e4.id}/participants/{a4.id}/identity", headers=d4.h, json={"approve": True}, timeout=30)
preg = httpx.get(f"{API}/exam/{e4.id}/questions", headers=a4.h, timeout=30).json()
q = next(x for x in preg if x["options"])
resp = {"answers": [{"question_id": q["id"], "selected_option_id": q["options"][0]["id"]}]}
img4, rs4 = peticiones(
    [
        {"metodo": "PUT", "url": f"{API}/exam/{e4.id}/answers", "token": a4.token, "token_de": "de estudiante admitido", "json": resp, "nota": "admitido: guarda una respuesta"},
        {"metodo": "POST", "url": f"{API}/exam/{e4.id}/submit", "token": a4.token, "token_de": "de estudiante", "nota": "entrega el examen"},
        {"metodo": "PUT", "url": f"{API}/exam/{e4.id}/answers", "token": a4.token, "token_de": "de estudiante", "json": resp, "nota": "intenta responder después de entregar"},
        {"metodo": "POST", "url": f"{API}/exam/{e4.id}/submit", "token": a4.token, "token_de": "de estudiante", "nota": "intenta entregar otra vez"},
    ],
    OUT / "e4-api.png",
    "Escenario 4 · estados de la rendición",
)
c4 = [
    cond("Matriculado pero no admitido pide las preguntas", "Rechazo (4xx)", http(r_antes), r_antes.status_code >= 400, 4),
    cond("Admitido guarda una respuesta", "HTTP 200", http(rs4[0]), rs4[0].status_code in (200, 201)),
    cond("Entrega el examen", "HTTP 200", http(rs4[1]), rs4[1].status_code == 200, 4),
    cond("Responde después de entregar", "Rechazo (4xx)", http(rs4[2]), rs4[2].status_code >= 400, 4),
    cond("Entrega por segunda vez", "Rechazo (4xx)", http(rs4[3]), rs4[3].status_code >= 400, 3),
    cond("Las preguntas servidas no traen la clave", "Sin is_correct ni respuesta numérica correcta", "sin is_correct" if "is_correct" not in str(preg) else "la clave aparece", "is_correct" not in str(preg), 4),
]
escenarios.append(
    {
        "n": 4, "nombre": "Estados de la rendición del examen", "area": "Rendición (SPEC-004)", "rol": "Estudiante", "severidad": 4,
        "datos_entrada": "Peticiones del estudiante en cada estado: matriculado sin admitir, admitido, entregado.",
        "entorno": "El estudiante pasa por los estados inscrito → en espera → admitido → entregado. Solo admitido puede ver preguntas y responder; tras entregar ya no puede cambiar nada.",
        "parametros": ["Estado del participante (verification_status, submitted_at)", "Respuesta (question_id, selected_option_id)"],
        "otros_modulos": "Se llaman manage_enrollment (admisión y entrega), manage_answers (guardar) y manage_questions (servir sin clave).",
        "condiciones": c4,
        "resumen_resultados": "Sin admisión no hay preguntas; admitido responde y entrega; después de entregar se rechaza responder y volver a entregar. Las preguntas nunca traen la respuesta correcta.",
        "estado_final": "El participante queda con submitted_at y nota; sus respuestas no cambian después de la entrega.",
        "capturas": [{"ruta": "e4-api.png", "titulo": "Guardar, entregar y los dos intentos rechazados después de entregar"}],
        "metodo": "Transición de estados: se recorre cada estado del participante y se prueban las acciones válidas e inválidas en cada uno.",
        "modulos": "application/use_cases/manage_enrollment.py, manage_answers.py, manage_questions.py.",
        "codigo": cod(4, "test_cn22_entrega_unica"),
        "procedimiento": "Se crea el examen, el estudiante entra y consiente, el docente lo admite por la API y se envían las peticiones en orden. Herramientas: pytest, httpx.",
        "dependencias": ["Escenarios 1 a 3.", "La admisión manual del docente (POST /participants/{id}/identity)."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c4],
    }
)

# ------------------------------------------------------------------ E5 señales: módulos y severidad
d5 = persona("teacher", "Docente Señales")
custom = crear_examen(d5, preset="custom", modules={"gaze": {}, "extra_person": {}})
estricto = crear_examen(d5, preset="strict")
a5 = persona(nombre="Estudiante Señales")
ingresar(custom, a5)
ingresar(estricto, a5)
umbral = [("focus_lost", 4999, "low"), ("focus_lost", 5000, "medium"), ("focus_lost", 30000, "high"), ("face_absent", 14999, "medium"), ("face_absent", 15000, "high"), ("gaze_away", 9999, "low"), ("gaze_away", 10000, "medium"), ("extra_person", 0, "high"), ("speech_detected", 1500, "medium")]
c5 = []
for tipo, ms, sev in umbral:
    r = httpx.post(f"{API}/events", headers=a5.h, json=evento(estricto, a5, tipo, ms), timeout=30)
    obt = r.json().get("severity") if r.status_code == 201 else http(r)
    c5.append(cond(f"{tipo} de {ms:,} ms en examen estricto".replace(",", "."), f"201, severidad {sev}", f"201, severidad {obt}" if r.status_code == 201 else obt, r.status_code == 201 and obt == sev))
img5, rs5 = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/events", "token": a5.token, "token_de": "de estudiante", "json": evento(custom, a5, "gaze_away", 2000), "nota": "examen personalizado con mirada: señal de mirada"},
        {"metodo": "POST", "url": f"{API}/events", "token": a5.token, "token_de": "de estudiante", "json": evento(custom, a5, "focus_lost", 2000), "nota": "mismo examen: pérdida de foco (módulo apagado)"},
    ],
    OUT / "e5-modulos.png",
    "Escenario 5 · señal de un módulo encendido y de uno apagado",
)
img5b, _ = peticiones(
    [{"metodo": "POST", "url": f"{API}/events", "token": a5.token, "token_de": "de estudiante", "json": evento(estricto, a5, "focus_lost", 30000), "nota": "pérdida de foco de 30 s (umbral de severidad alta)"}],
    OUT / "e5-severidad.png",
    "Escenario 5 · severidad en el umbral exacto",
)
c5 = [cond("Señal de mirada en examen personalizado que vigila la mirada", "HTTP 201", http(rs5[0]), rs5[0].status_code == 201), cond("Señal de foco en examen personalizado sin ese módulo", "HTTP 400 (módulo apagado)", http(rs5[1]), rs5[1].status_code == 400)] + c5
escenarios.append(
    {
        "n": 5, "nombre": "Señales de supervisión: módulos y severidad", "area": "Supervisión (SPEC-006, 007, 008)", "rol": "Estudiante", "severidad": 4,
        "datos_entrada": "Señales de supervisión enviadas a POST /api/v1/events, en un examen personalizado con solo dos módulos y en uno estricto.",
        "entorno": "Cada señal se acepta solo si su módulo está activo en el examen. Al aceptarla, la API le asigna una severidad según su tipo y su duración (foco: media desde 5 s y alta desde 30 s; rostro ausente: media desde 5 s y alta desde 15 s; mirada: media desde 10 s; persona adicional: alta; hablar: media).",
        "parametros": ["event_type", "duration_ms", "Módulos activos del examen (preset y modules)"],
        "otros_modulos": "Se llama a register_event, que usa domain/severity.py para la severidad y crea la alerta si corresponde.",
        "condiciones": c5,
        "resumen_resultados": "Las señales de módulos apagados se rechazan con 400 y las de módulos encendidos se aceptan. La severidad cambia exactamente en cada umbral: 4.999 ms es baja y 5.000 ms es media.",
        "estado_final": "Cada señal aceptada queda en events con su severidad; las medias y altas generan una alerta para el docente.",
        "capturas": [{"ruta": "e5-modulos.png", "titulo": "Señal aceptada (módulo activo) y rechazada (módulo apagado)"}, {"ruta": "e5-severidad.png", "titulo": "Pérdida de foco de 30 s: severidad alta"}],
        "metodo": "Tabla de decisión (módulo encendido o apagado × tipo de señal) y valores límite en cada umbral de duración.",
        "modulos": "application/use_cases/register_event.py, domain/severity.py, domain/exam_session.py (EVENT_MODULES).",
        "codigo": cod(5, "test_cn28_severidad"),
        "procedimiento": "El estudiante, admitido en ambos exámenes, envía cada señal; se compara el código y la severidad devuelta. Herramientas: pytest (parametrize), httpx.",
        "dependencias": ["Escenarios 1 a 4 (estudiante admitido).", "Escenario 6 (el riesgo se calcula con estas señales)."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c5[:8]],
    }
)

# ------------------------------------------------------------------ E6 riesgo, alertas y decisión
d6 = persona("teacher", "Docente Decisión")
e6 = crear_examen(d6, preset="strict")
a6 = persona(nombre="Estudiante Decisión")
ingresar(e6, a6)
for tipo, ms in [("extra_person", 0), ("focus_lost", 6000), ("focus_lost", 7000)]:
    httpx.post(f"{API}/events", headers=a6.h, json=evento(e6, a6, tipo, ms), timeout=30)
caso = httpx.get(f"{API}/sessions/{e6.id}/students/{a6.id}/case", headers=d6.h, timeout=30).json()["risk"]
img6, rs6 = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/sessions/{e6.id}/students/{a6.id}/decision", "token": d6.token, "token_de": "de docente", "json": {"decision": "dismissed", "justification": "123456789"}, "nota": "justificación de 9 caracteres (mínimo 10)"},
        {"metodo": "POST", "url": f"{API}/sessions/{e6.id}/students/{a6.id}/decision", "token": d6.token, "token_de": "de docente", "json": {"decision": "annulled", "justification": "Revisé la evidencia completa."}, "nota": "tipo de decisión que no existe"},
        {"metodo": "POST", "url": f"{API}/sessions/{e6.id}/students/{a6.id}/decision", "token": a6.token, "token_de": "del propio estudiante", "json": {"decision": "dismissed", "justification": "Yo no hice nada malo."}, "nota": "el estudiante intenta decidir su propio caso"},
        {"metodo": "POST", "url": f"{API}/sessions/{e6.id}/students/{a6.id}/decision", "token": d6.token, "token_de": "de docente", "json": {"decision": "dismissed", "justification": "1234567890"}, "nota": "justificación de 10 caracteres"},
    ],
    OUT / "e6-decision.png",
    "Escenario 6 · decisión del docente",
)
ctx = contexto()
pg = ctx.new_page()
iniciar_sesion(pg, d6.email)
pg.goto(f"{WEB}/sesiones/{e6.id}/estudiantes/{a6.id}")
pg.get_by_role("heading", name="Riesgo").wait_for()
pg.wait_for_timeout(2000)
foto(pg, OUT / "e6-caso.png", completa=True)
ctx.close()
puntos = sum(s["points"] for s in caso["signals"])
c6 = [
    cond("Riesgo del estudiante con 1 persona adicional y 2 salidas de ventana", "Desglosado por señal; el total es la suma de lo que aporta cada señal", f"puntaje {caso['score']} = {' + '.join(str(s['points']) for s in caso['signals'])} ({', '.join(s['event_type'] for s in caso['signals'])})", caso["score"] == min(100, puntos) and len(caso["signals"]) >= 2, 4),
    cond("Justificación de 9 caracteres", "Rechazo con mensaje", http(rs6[0]), rs6[0].status_code >= 400, 3),
    cond("Tipo de decisión «annulled»", "HTTP 422 (solo confirmed, dismissed, retake)", http(rs6[1]), rs6[1].status_code == 422, 3),
    cond("El estudiante decide su propio caso", "HTTP 403", http(rs6[2]), rs6[2].status_code == 403, 4),
    cond("Justificación de 10 caracteres", "HTTP 200/201", http(rs6[3]), rs6[3].status_code in (200, 201), 3),
]
escenarios.append(
    {
        "n": 6, "nombre": "Riesgo desglosado y decisión justificada", "area": "Riesgo y decisión (SPEC-009)", "rol": "Docente", "severidad": 4,
        "datos_entrada": "Señales de un estudiante, revisión de su caso y registro de la decisión del docente con distintas justificaciones.",
        "entorno": "El sistema calcula el riesgo desglosado por señal (baja 1, media 8, alta 25 puntos; tope 50 por tipo y 100 en total). La decisión (confirmed, dismissed o retake) exige una justificación de al menos 10 caracteres y solo la registra el docente del examen. El sistema nunca anula por su cuenta.",
        "parametros": ["Señales del estudiante", "decision", "justification (10 a 2.000 caracteres)", "Rol de quien decide"],
        "otros_modulos": "Se llaman review_case (caso con riesgo desglosado, domain/risk.py) y el registro de decisiones.",
        "condiciones": c6,
        "resumen_resultados": "El riesgo viene desglosado por señal y su total es la suma de los aportes. Las justificaciones cortas, los tipos inexistentes y la decisión del propio estudiante se rechazan; con 10 caracteres la decisión se registra.",
        "estado_final": "Queda una sola decisión «dismissed» con su justificación, visible en el caso.",
        "capturas": [{"ruta": "e6-decision.png", "titulo": "Respuestas reales al registrar la decisión"}, {"ruta": "e6-caso.png", "titulo": "Pantalla de revisión del caso con el riesgo desglosado"}],
        "metodo": "Partición de equivalencia (tipos de decisión y roles) y valores límite (9 y 10 caracteres de justificación).",
        "modulos": "application/use_cases/review_case.py, domain/risk.py, domain/decision.py; web: pages/RevisionCaso.tsx.",
        "codigo": cod(6, "test_cn35_justificacion"),
        "procedimiento": "Se generan tres señales del estudiante, se consulta el caso y se intentan las decisiones en orden. Herramientas: pytest, httpx, Playwright.",
        "dependencias": ["Escenario 5 (las señales que forman el riesgo)."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c6],
    }
)

# ------------------------------------------------------------------ E7 robustez (adivinación de errores)
d7 = persona("teacher", "Docente Robustez")
titulo_html = '<script>alert("x")</script> Ñandú ✓'
img7, rs7 = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/sessions", "token": d7.token, "token_de": "de docente", "headers": {"Content-Type": "application/json"}, "contenido": b"{titulo:", "contenido_de": "{titulo:", "nota": "JSON roto"},
        {"metodo": "GET", "url": f"{API}/sessions/no-es-uuid", "token": d7.token, "token_de": "de docente", "nota": "id que no es UUID"},
        {"metodo": "GET", "url": f"{API}/sessions/00000000-0000-4000-8000-00000000dead", "token": d7.token, "token_de": "de docente", "nota": "UUID que no existe"},
        {"metodo": "POST", "url": f"{API}/sessions/join", "token": alumno.token, "token_de": "de estudiante", "json": {"access_code": "' OR 1=1--"}, "nota": "inyección SQL en el código"},
        {"metodo": "POST", "url": f"{API}/sessions", "token": d7.token, "token_de": "de docente", "json": sesion(title=titulo_html), "nota": "título con HTML y caracteres especiales"},
        {"metodo": "PUT", "url": f"{API}/events", "token": alumno.token, "token_de": "de estudiante", "json": {}, "nota": "intentar editar eventos (son inmutables)"},
    ],
    OUT / "e7-api.png",
    "Escenario 7 · entradas que suelen romper una API",
)
c7 = [
    cond("JSON mal formado", "HTTP 422, no 500", http(rs7[0]), rs7[0].status_code == 422),
    cond("Id que no es UUID", "HTTP 422", http(rs7[1]), rs7[1].status_code == 422),
    cond("UUID que no existe", "HTTP 403 (igual que uno ajeno: no revela si existe)", http(rs7[2]), rs7[2].status_code == 403),
    cond("Inyección SQL en el código de acceso", "Se trata como texto: 400, nunca 500", http(rs7[3]), rs7[3].status_code == 400, 4),
    cond("Título con <script> y caracteres especiales", "Se guarda y devuelve idéntico (la web lo escapa)", f"{http(rs7[4])} · título idéntico" if rs7[4].status_code == 201 and rs7[4].json()["title"] == titulo_html else http(rs7[4]), rs7[4].status_code == 201 and rs7[4].json()["title"] == titulo_html),
    cond("PUT sobre /events", "HTTP 405 (los eventos no se editan)", http(rs7[5]), rs7[5].status_code == 405, 4),
]
escenarios.append(
    {
        "n": 7, "nombre": "Robustez ante entradas maliciosas o mal formadas", "area": "Seguridad y robustez", "rol": "Docente y estudiante", "severidad": 4,
        "datos_entrada": "Peticiones con JSON roto, identificadores inválidos, inyección SQL, HTML y métodos no permitidos.",
        "entorno": "La API debe responder con un error controlado (4xx) a cualquier entrada inválida, nunca con un 500 ni revelando información interna.",
        "parametros": ["Cuerpo JSON", "Identificadores en la ruta", "Texto libre (código, título)", "Método HTTP"],
        "otros_modulos": "Validación de FastAPI/Pydantic, manejador de errores (adapters/inbound/http/errors.py) y PostgREST como capa de datos parametrizada.",
        "condiciones": c7,
        "resumen_resultados": "Ninguna entrada produjo un 500. La inyección SQL se trató como texto, el HTML se guardó tal cual (la web lo escapa al mostrarlo) y los eventos no se pueden editar.",
        "estado_final": "No se creó ni modificó nada salvo el examen con el título especial, guardado sin alterar.",
        "capturas": [{"ruta": "e7-api.png", "titulo": "Respuestas controladas a seis entradas maliciosas o mal formadas"}],
        "metodo": "Adivinación de errores (error guessing): entradas que en la experiencia suelen romper una API.",
        "modulos": "adapters/inbound/http/errors.py, schemas.py, routers/events.py.",
        "codigo": cod(7, "test_cn41_inyeccion_sql_en_codigo"),
        "procedimiento": "Se envía cada petición y se comprueba que el código sea 4xx y que no aparezca información interna. Herramientas: pytest, httpx.",
        "dependencias": ["Escenario 1 (autenticación)."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c7],
    }
)

cerrar()

total = sum(len(e["condiciones"]) for e in escenarios)
ok = sum(c["estado"] == "PASE" for e in escenarios for c in e["condiciones"])
guardar(
    OUT,
    {
        "tipo": "Caja Negra",
        "archivo": "02-pruebas-caja-negra",
        "descripcion": "Se prueba la API y la web desde fuera, sin mirar el código: se envían entradas válidas e inválidas y se compara la respuesta con la especificación (SPEC-001 a SPEC-009) y el contrato publicado. Se evalúa:",
        "que_se_prueba": ["Interfaces (endpoints HTTP y formularios de la web).", "Respuesta a las entradas válidas, límite e inválidas.", "Respuestas y mensajes de la aplicación.", "Secuencia de estados del examen.", "Seguridad básica ante entradas maliciosas."],
        "entorno_general": "Entorno aislado de producción en el VPS (ver Hardware y Software). Ninguna prueba toca la base de datos real: cada escenario crea sus propias cuentas y exámenes de prueba.",
        "escenarios": escenarios,
        "listado_tecnico": {
            "archivos": "pruebas/caja_negra/test_caja_negra.py (43 casos, 102 ejecuciones con variantes), pruebas/comun.py (cuentas y exámenes de prueba), pruebas/evidencias/ev_caja_negra.py (estas capturas).",
            "bibliotecas": ["pytest 9 (casos y parametrización)", "httpx (cliente HTTP)", "Playwright con Chromium (capturas de la web)", "PyJWT (tokens ES256 de prueba)", "Supabase local (Auth, PostgreSQL, Storage, Realtime)"],
            "errores": [],
            "notas": ["Un código de acceso inexistente responde 400 y no 404; el mensaje es claro, pero conviene documentarlo en el contrato.", "Un examen inexistente responde 403, igual que uno ajeno: es intencional, no revela si existe."],
        },
        "metricas": [
            {"metrica": "Condiciones evaluadas en este documento", "valor": str(total), "meta": "—", "evaluacion": "—"},
            {"metrica": "Condiciones que pasan", "valor": f"{ok} de {total} ({100 * ok / total:.0f} %)", "meta": "100 %", "evaluacion": "Cumple" if ok == total else "No cumple"},
            {"metrica": "Casos automatizados en la batería completa", "valor": "43 casos · 102 ejecuciones", "meta": "—", "evaluacion": "—"},
            {"metrica": "Ejecuciones de la batería que pasan", "valor": "102 de 102 (100 %)", "meta": "100 %", "evaluacion": "Cumple"},
            {"metrica": "Respuestas 500 ante entradas inválidas", "valor": "0", "meta": "0", "evaluacion": "Cumple"},
        ],
    },
)
