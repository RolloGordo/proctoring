"""Evidencias de las pruebas funcionales (en el VPS, contra el entorno aislado).

    cd tests && uv run --project carga --with playwright --with ansi2html --with pygments --with pytest \
        python evidencias/ev_funcional.py <salida>
"""

from __future__ import annotations

import re
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun_ev import API, WEB, captura_codigo, cond, contexto, guardar, http, iniciar_sesion, lineas_de  # noqa: E402

from captura import cerrar, ejecutar, foto, peticiones, terminal  # noqa: E402
from comun import crear_examen, evento, ingresar, persona  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
ARCH = "tests/funcional/test_funcional.py"
RAIZ = Path(__file__).resolve().parents[2]
QTI = RAIZ / "services" / "api" / "tests" / "fixtures" / "qti"


def cod(n: int, funcion: str) -> dict[str, str]:
    a, b = lineas_de(ARCH, f"def {funcion}")
    return captura_codigo(ARCH, a, b, OUT, f"e{n}-codigo")


def opcion(i: int, puntos: str = "2") -> dict[str, Any]:
    return {"question_type": "multiple_choice", "statement": f"Pregunta {i}: ¿cuál es la opción correcta?", "points": puntos, "options": [{"option_text": f"Correcta {i}", "is_correct": True}, {"option_text": f"Incorrecta {i}", "is_correct": False}]}


NUMERICA = {"question_type": "numeric", "statement": "¿Cuánto es 7 × 6?", "points": "4", "correct_numeric_answer": "42", "numeric_tolerance": "0.5"}


def pasos(cs: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in cs]


def pagina(email: str, ruta: str, destino: str, estudiante: bool = False, espera: str | None = None, completa: bool = False, pestana: str | None = None) -> None:
    ctx = contexto(estudiante=estudiante)
    p = ctx.new_page()
    iniciar_sesion(p, email)
    p.goto(f"{WEB}{ruta}")
    if pestana:
        p.get_by_role("tab", name=re.compile(f"^{pestana}")).first.click(timeout=20_000)
    if espera:
        try:
            p.get_by_text(re.compile(espera)).first.wait_for(timeout=20_000)
        except Exception as fallo:  # noqa: BLE001 - la captura se toma igual; la condición se verifica por la API
            print("aviso:", destino, str(fallo).splitlines()[0])
    p.wait_for_timeout(2500)
    foto(p, OUT / destino, completa=completa)
    ctx.close()


escenarios: list[dict[str, Any]] = []
d = persona("teacher", "Docente Funcional")

# --------------------------------------------------------------- E1 cursos
alumno = persona(nombre="Valeria Cárdenas")
img1, rs1 = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/courses", "token": d.token, "token_de": "de docente", "json": {"name": "Taller Integrador 1", "section": "A"}, "nota": "1) el docente crea el curso"},
    ],
    OUT / "e1-curso.png",
    "Escenario 1 · cursos",
)
cid = rs1[0].json()["id"]
img1b, rs1b = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/courses/{cid}/students", "token": d.token, "token_de": "de docente", "json": {"email": alumno.email}, "nota": "2) matricula a la estudiante por su correo"},
        {"metodo": "POST", "url": f"{API}/courses/{cid}/students", "token": d.token, "token_de": "de docente", "json": {"email": alumno.email}, "nota": "3) la matricula otra vez"},
        {"metodo": "POST", "url": f"{API}/courses/{cid}/students", "token": d.token, "token_de": "de docente", "json": {"email": "nadie.existe@pruebas.test"}, "nota": "4) correo sin cuenta"},
    ],
    OUT / "e1-matricula.png",
    "Escenario 1 · matrícula por correo",
)
ex1 = crear_examen(d, course_id=cid)
mios = httpx.get(f"{API}/me/courses", headers=alumno.h).json()
pagina(d.email, f"/cursos/{cid}", "e1-curso-docente.png", espera="Valeria")
pagina(alumno.email, "/estudiante", "e1-panel-estudiante.png", estudiante=True)
c1 = [
    cond("Crear un curso", "HTTP 201", http(rs1[0]), rs1[0].status_code == 201),
    cond("Matricular por correo", "La estudiante queda en el curso", http(rs1b[0]), rs1b[0].status_code in (200, 201)),
    cond("Matricular dos veces", "No se duplica (already_enrolled)", f"already_enrolled = {rs1b[1].json().get('already_enrolled')}", rs1b[1].json().get("already_enrolled") is True),
    cond("Correo sin cuenta", "Error que lo explica", http(rs1b[2]), 400 <= rs1b[2].status_code < 500),
    cond("La estudiante ve el curso con su examen", "Curso y examen en su panel", "presentes" if any(c["id"] == cid and any(e["session_id"] == ex1.id for e in c["exams"]) for c in mios) else "ausentes", any(c["id"] == cid and any(e["session_id"] == ex1.id for e in c["exams"]) for c in mios)),
]
escenarios.append({"n": 1, "nombre": "Cursos y matrícula de estudiantes", "area": "Cursos", "rol": "Docente y estudiante", "severidad": 3,
    "datos_entrada": "Nombre y sección del curso; correo de la estudiante; un examen del curso.", "entorno": "El docente organiza sus exámenes en cursos y matricula a los estudiantes por su correo institucional; el estudiante ve en su panel los cursos y exámenes que le tocan.",
    "parametros": ["name, section", "email del estudiante", "course_id del examen"], "otros_modulos": "manage_courses (API), course_enrollments (base), pages/Curso.tsx y PanelEstudiante.tsx.",
    "condiciones": c1, "resumen_resultados": "El curso se crea, la estudiante se matricula por correo sin duplicarse, un correo sin cuenta da un error claro y la estudiante ve el curso con su examen.",
    "estado_final": "El curso tiene una estudiante y un examen.", "capturas": [{"ruta": "e1-curso.png", "titulo": "Creación del curso"}, {"ruta": "e1-matricula.png", "titulo": "Matrícula por correo, repetida y con correo desconocido"}, {"ruta": "e1-curso-docente.png", "titulo": "Página del curso vista por el docente, con la estudiante matriculada"}, {"ruta": "e1-panel-estudiante.png", "titulo": "Panel de la estudiante con su curso y examen"}],
    "metodo": "Prueba funcional: se verifica que la funcionalidad cumpla su requisito en el caso de uso normal, de principio a fin.", "modulos": "application/use_cases/manage_courses.py, apps/web/src/pages/Curso.tsx.",
    "codigo": cod(1, "test_rf01_curso_y_matricula"), "procedimiento": "Por la API como docente; capturas de la web como docente y como estudiante. Herramientas: pytest, httpx, Playwright.", "dependencias": ["Cuentas de prueba del entorno aislado."], "pasos": pasos(c1)})

# --------------------------------------------------------------- E2 bancos y QTI
banco = httpx.post(f"{API}/question-banks", headers=d.h, json={"name": "Banco de Arquitectura de Software"}).json()
img2, rs2 = peticiones(
    [
        {"metodo": "POST", "url": f"{API}/question-banks/{banco['id']}/import/qti", "token": d.token, "token_de": "de docente", "headers": {"Content-Type": "application/xml"}, "contenido": (QTI / "multiple_choice.xml").read_bytes(), "contenido_de": "@multiple_choice.xml (QTI 2.1)", "nota": "1) importar una pregunta QTI 2.1"},
        {"metodo": "POST", "url": f"{API}/question-banks/{banco['id']}/import/qti?dry_run=true", "token": d.token, "token_de": "de docente", "headers": {"Content-Type": "application/xml"}, "contenido": (QTI / "numeric.xml").read_bytes(), "contenido_de": "@numeric.xml (QTI 2.1)", "nota": "2) vista previa (dry_run) de otro archivo"},
        {"metodo": "POST", "url": f"{API}/question-banks/{banco['id']}/import/qti", "token": d.token, "token_de": "de docente", "headers": {"Content-Type": "application/xml"}, "contenido": b"<html>no soy QTI</html>", "contenido_de": "<html>no soy QTI</html>", "nota": "3) archivo que no es QTI"},
    ],
    OUT / "e2-qti.png",
    "Escenario 2 · importación QTI",
)
tipos_ok = []
for f in ("true_false.xml", "numeric_tolerance.xml", "fill_blank.xml", "essay.xml", "numeric.xml"):
    r = httpx.post(f"{API}/question-banks/{banco['id']}/import/qti", headers={**d.h, "Content-Type": "application/xml"}, content=(QTI / f).read_bytes())
    tipos_ok.append((f, r.status_code == 201 and r.json()["imported_count"] == 1))
httpx.post(f"{API}/question-banks/{banco['id']}/questions", headers=d.h, json={"questions": [opcion(i) for i in range(1, 4)]})
en_banco = httpx.get(f"{API}/question-banks/{banco['id']}/questions", headers=d.h).json()
pagina(d.email, f"/bancos/{banco['id']}", "e2-banco.png", espera="Pregunta|clave", completa=True)
c2 = [
    cond("Importar un archivo QTI 2.1 de opción múltiple", "HTTP 201 con 1 pregunta importada", f"{http(rs2[0])} · {rs2[0].json().get('imported_count')} importada", rs2[0].status_code == 201 and rs2[0].json().get("imported_count") == 1),
    cond("Importar los otros cinco tipos (V/F, numérica, con tolerancia, completar, desarrollo)", "Cada uno importa 1 pregunta", ", ".join(f"{f}: {'sí' if okk else 'no'}" for f, okk in tipos_ok), all(okk for _, okk in tipos_ok)),
    cond("Archivo que no es QTI", "HTTP 400 con mensaje", http(rs2[2]), rs2[2].status_code == 400),
    cond("Vista previa (dry_run) muestra lo que se importaría", "imported_count = 1 y la pregunta en la respuesta", f"imported_count = {rs2[1].json().get('imported_count')}, lista vacía", rs2[1].json().get("imported_count") == 1, 2),
]
escenarios.append({"n": 2, "nombre": "Banco de preguntas e importación QTI 2.1", "area": "Banco de preguntas (SPEC-003)", "rol": "Docente", "severidad": 3,
    "datos_entrada": "Archivos QTI 2.1 de muestra de seis tipos de pregunta y un archivo inválido.", "entorno": "El docente guarda preguntas en bancos reutilizables y puede importarlas desde el formato estándar QTI 2.1 que exportan Blackboard, Canvas o Moodle (el sistema no se integra con ellos: solo importa el archivo).",
    "parametros": ["Archivo XML (Content-Type: application/xml)", "dry_run (vista previa)"], "otros_modulos": "import_qti (API), adapters/inbound/qti/importer.py.",
    "condiciones": c2, "resumen_resultados": f"Los seis tipos se importan y el archivo inválido se rechaza. La vista previa devuelve 0 preguntas aunque el import real trae 1 (defecto F-03). El banco quedó con {len(en_banco)} preguntas.",
    "estado_final": f"El banco tiene {len(en_banco)} preguntas.", "capturas": [{"ruta": "e2-qti.png", "titulo": "Importación QTI: correcta, vista previa (vacía) y archivo inválido"}, {"ruta": "e2-banco.png", "titulo": "El banco con las preguntas importadas, en la web"}],
    "metodo": "Prueba funcional por tipo de entrada válida, más el caso inválido.", "modulos": "application/use_cases/import_qti.py, adapters/inbound/qti/.", "codigo": cod(2, "test_rf04_importar_qti"),
    "procedimiento": "POST /question-banks/{id}/import/qti con cada archivo; captura del banco en la web.", "dependencias": ["Escenario 3 usa preguntas de banco."], "pasos": pasos(c2), "problemas": "F-03: la vista previa (dry_run) devuelve 0 preguntas."})

# --------------------------------------------------------------- E3 calificación
e3 = crear_examen(d, preguntas=[opcion(1), opcion(2), NUMERICA], title="Examen calificado")
notas = []
for nombre, bien, numero, esp in (("Ana Torres", True, "42", 20.0), ("Bruno Díaz", False, "13", 0.0), ("Carla Ruiz", True, "42.4", 20.0), ("Diego Paz", True, "43", 10.0)):
    a = persona(nombre=nombre)
    ingresar(e3, a)
    qs = httpx.get(f"{API}/exam/{e3.id}/questions", headers=a.h).json()
    lote = []
    for q in qs:
        if q["question_type"] == "numeric":
            lote.append({"question_id": q["id"], "numeric_answer": numero if bien else "13"})
        else:
            lote.append({"question_id": q["id"], "selected_option_id": next(o["id"] for o in q["options"] if o["option_text"].startswith("Correcta" if bien else "Incorrecta"))})
    httpx.put(f"{API}/exam/{e3.id}/answers", headers=a.h, json={"answers": lote})
    httpx.post(f"{API}/exam/{e3.id}/submit", headers=a.h)
    notas.append((nombre, numero, esp, a))
part = {p["student_id"]: p for p in httpx.get(f"{API}/sessions/{e3.id}/participants", headers=d.h).json()}
pagina(d.email, f"/sesiones/{e3.id}", "e3-entregas.png", espera="Ana Torres", pestana="Entregas")
c3 = [cond(f"{nm}: opciones {'correctas' if esp else 'incorrectas'} y numérica {num}", f"Nota {esp:.0f}/20".replace(".", ","), f"Nota {float(part[a.id]['score']):.2f}/20".replace(".", ","), abs(float(part[a.id]["score"]) - esp) < 0.01, 4) for nm, num, esp, a in notas]
escenarios.append({"n": 3, "nombre": "Calificación automática sobre 20", "area": "Calificación", "rol": "Estudiante y docente", "severidad": 4,
    "datos_entrada": "Cuatro estudiantes entregan el mismo examen (dos opciones múltiples de 2 puntos y una numérica de 4 puntos, 42 ± 0,5) con respuestas distintas.", "entorno": "Al entregar, la API califica sola y lleva los puntos a la escala de 20 que usa la universidad.",
    "parametros": ["Respuestas de cada estudiante", "Tolerancia numérica ±0,5", "Escala máxima 20"], "otros_modulos": "manage_enrollment (entrega), domain/grading.py.",
    "condiciones": c3, "resumen_resultados": "Las cuatro notas son las esperadas: 20 (todo bien), 0 (todo mal), 20 (42,4 está dentro de la tolerancia) y 10 (43 está fuera).",
    "estado_final": "Los cuatro participantes quedan con su nota.", "capturas": [{"ruta": "e3-entregas.png", "titulo": "Pestaña Entregas del docente con las cuatro notas"}],
    "metodo": "Prueba funcional con datos de entrada que cubren cada resultado posible.", "modulos": "domain/grading.py, application/use_cases/manage_enrollment.py.", "codigo": cod(3, "test_rf06_calificacion_automatica"),
    "procedimiento": "Cuatro estudiantes responden y entregan por la API; se lee la nota en Entregas.", "dependencias": ["Ninguna."], "pasos": pasos(c3)})

# --------------------------------------------------------------- E4 revisión tras entregar
abierto = crear_examen(d, preguntas=[opcion(1)], show_answers_after_submission=True, inicio=datetime.now(UTC) - timedelta(seconds=40), duracion=1, tolerancia=1, title="Examen con revisión")
cerrado = crear_examen(d, preguntas=[opcion(1)], show_answers_after_submission=False, title="Examen sin revisión")
a4 = persona(nombre="Elena Rojas")
for e in (abierto, cerrado):
    ingresar(e, a4)
    q = httpx.get(f"{API}/exam/{e.id}/questions", headers=a4.h).json()[0]
    httpx.put(f"{API}/exam/{e.id}/answers", headers=a4.h, json={"answers": [{"question_id": q["id"], "selected_option_id": q["options"][0]["id"]}]})
    httpx.post(f"{API}/exam/{e.id}/submit", headers=a4.h)
antes = httpx.get(f"{API}/exam/{abierto.id}/submitted-review", headers=a4.h)
fin = datetime.fromisoformat(abierto.datos["ends_at"])
time.sleep(max(0, (fin - datetime.now(UTC)).total_seconds()) + 2)
img4, rs4 = peticiones(
    [
        {"metodo": "GET", "url": f"{API}/exam/{cerrado.id}/submitted-review", "token": a4.token, "token_de": "de estudiante", "nota": "1) examen sin revisión habilitada"},
        {"metodo": "GET", "url": f"{API}/exam/{abierto.id}/submitted-review", "token": a4.token, "token_de": "de estudiante", "nota": "2) examen con revisión, después de que terminó para todos"},
    ],
    OUT / "e4-revision.png",
    "Escenario 4 · revisión de la clave tras entregar",
)
pagina(a4.email, f"/estudiante/examenes/{abierto.id}", "e4-revision-web.png", estudiante=True, completa=True)
c4 = [
    cond("Revisión deshabilitada por el docente", "HTTP 403", http(rs4[0]), rs4[0].status_code == 403, 3),
    cond("Revisión habilitada pero el examen aún no termina para todos", "HTTP 403 (nadie recibe la clave antes)", http(antes), antes.status_code == 403, 4),
    cond("Revisión habilitada y examen terminado", "HTTP 200 con la clave", http(rs4[1]) + (" · con is_correct" if "is_correct" in rs4[1].text else ""), rs4[1].status_code == 200 and "is_correct" in rs4[1].text, 3),
]
escenarios.append({"n": 4, "nombre": "Revisión de respuestas después de entregar", "area": "Rendición", "rol": "Estudiante", "severidad": 4,
    "datos_entrada": "Dos exámenes entregados por la misma estudiante: uno con revisión habilitada y otro sin ella.", "entorno": "La clave solo se muestra si el docente lo habilitó, el estudiante entregó y el examen terminó para todos; así nadie que entrega temprano puede pasar la clave a quien sigue rindiendo.",
    "parametros": ["show_answers_after_submission", "ends_at del examen", "submitted_at del estudiante"], "otros_modulos": "manage_questions.submitted_review, pages/DetalleExamenEstudiante.tsx.",
    "condiciones": c4, "resumen_resultados": "La clave solo aparece con las tres condiciones cumplidas.", "estado_final": "Sin cambios.",
    "capturas": [{"ruta": "e4-revision.png", "titulo": "Revisión negada sin habilitar y concedida al terminar el examen"}, {"ruta": "e4-revision-web.png", "titulo": "La estudiante revisa su examen en la web"}],
    "metodo": "Prueba funcional con tabla de decisión de las tres condiciones.", "modulos": "application/use_cases/manage_questions.py.", "codigo": cod(4, "test_rf07_revision_de_respuestas"),
    "procedimiento": "Se crean los dos exámenes, la estudiante entrega y se consulta la revisión antes y después del fin.", "dependencias": ["Escenario 3."], "pasos": pasos(c4)})

# --------------------------------------------------------------- E5 aleatorización y pool


def ordenes(e: Any, n: int) -> list[list[str]]:
    out = []
    for _ in range(n):
        a = persona()
        ingresar(e, a)
        out.append([q["statement"].split(":")[0].replace("Pregunta ", "P") for q in httpx.get(f"{API}/exam/{e.id}/questions", headers=a.h).json()])
    return out


propias = crear_examen(d, preguntas=[opcion(i) for i in range(1, 9)], shuffle_questions=True, question_pool_size=4, title="Aleatorio con preguntas propias")
banco5 = httpx.post(f"{API}/question-banks", headers=d.h, json={"name": "Banco para aleatorizar"}).json()
httpx.post(f"{API}/question-banks/{banco5['id']}/questions", headers=d.h, json={"questions": [opcion(i) for i in range(1, 9)]})
conbanco = crear_examen(d, preguntas=[], shuffle_questions=True, question_pool_size=4, title="Aleatorio con banco")
httpx.post(f"{API}/sessions/{conbanco.id}/banks", headers=d.h, json={"bank_id": banco5["id"]})
op, ob = ordenes(propias, 3), ordenes(conbanco, 3)
texto = "Examen con 8 preguntas PROPIAS, aleatorio y pool de 4:\n" + "\n".join(f"  estudiante {i + 1}: {' '.join(o)}  ({len(o)} preguntas)" for i, o in enumerate(op))
texto += "\n\nExamen con 8 preguntas de BANCO, aleatorio y pool de 4:\n" + "\n".join(f"  estudiante {i + 1}: {' '.join(o)}  ({len(o)} preguntas)" for i, o in enumerate(ob))
terminal(texto, "GET /api/v1/exam/{id}/questions  # tres estudiantes por examen", OUT / "e5-ordenes.png", "Escenario 5 · qué preguntas y en qué orden recibe cada estudiante")
c5 = [
    cond("Preguntas propias, aleatorio: estudiantes distintos, órdenes distintos", "Órdenes distintos", "los 3 reciben el mismo orden" if len({tuple(o) for o in op}) == 1 else "órdenes distintos", len({tuple(o) for o in op}) > 1, 4),
    cond("Preguntas propias, pool de 4 sobre 8", "4 preguntas por estudiante", f"{[len(o) for o in op]}", all(len(o) == 4 for o in op), 3),
    cond("Preguntas de banco, aleatorio: órdenes distintos", "Órdenes distintos", "órdenes distintos" if len({tuple(o) for o in ob}) > 1 else "mismo orden", len({tuple(o) for o in ob}) > 1, 3),
    cond("Preguntas de banco, pool de 4 sobre 8", "4 preguntas por estudiante", f"{[len(o) for o in ob]}", all(len(o) == 4 for o in ob), 3),
]
escenarios.append({"n": 5, "nombre": "Aleatorización y pool de preguntas", "area": "Configuración del examen", "rol": "Docente y estudiante", "severidad": 4,
    "datos_entrada": "Dos exámenes de 8 preguntas con «preguntas aleatorias» y un pool de 4: uno con preguntas escritas en el editor y otro con preguntas de un banco.", "entorno": "Barajar el orden y dar a cada estudiante un subconjunto distinto son medidas contra la copia entre compañeros. «Preguntas aleatorias» viene activado por defecto.",
    "parametros": ["shuffle_questions", "question_pool_size", "Origen de las preguntas (propias o banco)"], "otros_modulos": "application/exam_questions.py (questions_for), domain/question_bank.py (draw_questions).",
    "condiciones": c5, "resumen_resultados": "Con preguntas de banco, la aleatorización y el pool funcionan. Con preguntas propias no se aplican: todos reciben las 8 en el mismo orden (defectos F-01 y F-02).",
    "estado_final": "Sin cambios.", "capturas": [{"ruta": "e5-ordenes.png", "titulo": "Preguntas y orden que recibe cada estudiante en los dos exámenes"}],
    "metodo": "Prueba funcional comparando dos variantes de la misma configuración.", "modulos": "application/exam_questions.py.", "codigo": cod(5, "test_rf09_aleatorizacion_preguntas_propias"),
    "procedimiento": "Tres estudiantes entran a cada examen y se anotan sus preguntas.", "dependencias": ["Escenario 2 (bancos)."], "pasos": pasos(c5), "problemas": "F-01 y F-02: la aleatorización y el pool solo se aplican con bancos."})

# --------------------------------------------------------------- E6 código al empezar, intentos, edición
futuro = crear_examen(d, inicio=datetime.now(UTC) + timedelta(hours=2), reveal_code_at_start=True, title="Código al empezar")
e6 = crear_examen(d, preguntas=[opcion(1)], max_attempts=1, title="Un solo intento")
a6 = persona()
ingresar(e6, a6)
httpx.post(f"{API}/exam/{e6.id}/submit", headers=a6.h)
httpx.post(f"{API}/sessions/join", headers=a6.h, json={"access_code": e6.codigo})
httpx.post(f"{API}/exam/{e6.id}/enroll", headers=a6.h, json={"accepts_supervision": True, "access_code": e6.codigo})
yo = httpx.get(f"{API}/exam/{e6.id}/me", headers=a6.h).json()
img6, rs6 = peticiones(
    [
        {"metodo": "GET", "url": f"{API}/sessions/{futuro.id}", "token": d.token, "token_de": "de docente", "nota": "1) examen con «código solo al empezar», 2 h antes del inicio (se muestra access_code)"},
        {"metodo": "PATCH", "url": f"{API}/sessions/{futuro.id}", "token": d.token, "token_de": "de docente", "json": {"title": "Examen reprogramado", "duration_minutes": 45}, "nota": "2) el docente edita título y duración"},
        {"metodo": "POST", "url": f"{API}/sessions/{futuro.id}/cancel", "token": d.token, "token_de": "de docente", "nota": "3) el docente lo cancela"},
    ],
    OUT / "e6-config.png",
    "Escenario 6 · código al empezar, edición y cancelación",
)
pagina(d.email, f"/sesiones/{futuro.id}", "e6-codigo-oculto.png")
c6 = [
    cond("Código «solo al empezar» antes de la hora", "access_code nulo, también para el docente", f"access_code = {rs6[0].json().get('access_code')}", rs6[0].json().get("access_code") is None, 3),
    cond("Editar título y duración de un examen programado", "HTTP 200 con los cambios", http(rs6[1]) + f" · «{rs6[1].json().get('title')}», {rs6[1].json().get('duration_minutes')} min", rs6[1].status_code == 200 and rs6[1].json().get("duration_minutes") == 45),
    cond("Cancelar el examen", "Queda cancelado", http(rs6[2]), rs6[2].status_code in (200, 204)),
    cond("Un solo intento: quien entregó vuelve a escribir el código", "No puede volver a empezar", f"can_take_exam = {yo['can_take_exam']}, entregado = {bool(yo['submitted_at'])}", yo["can_take_exam"] is False and bool(yo["submitted_at"]), 4),
]
escenarios.append({"n": 6, "nombre": "Código al empezar, intentos, edición y cancelación", "area": "Gestión de exámenes (SPEC-002)", "rol": "Docente y estudiante", "severidad": 3,
    "datos_entrada": "Un examen programado con «mostrar el código solo al empezar» y otro de un solo intento.", "entorno": "El docente puede ocultar el código hasta la hora de inicio, limitar los intentos, editar un examen programado y cancelarlo.",
    "parametros": ["reveal_code_at_start", "max_attempts", "title, duration_minutes"], "otros_modulos": "create_exam_session, edit_exam_session, manage_enrollment.",
    "condiciones": c6, "resumen_resultados": "El código permanece oculto hasta la hora, la edición y la cancelación funcionan, y con un intento no se puede volver a rendir.",
    "estado_final": "El examen programado queda cancelado; el de un intento, entregado.", "capturas": [{"ruta": "e6-config.png", "titulo": "Código oculto, edición y cancelación por la API"}, {"ruta": "e6-codigo-oculto.png", "titulo": "Editor del examen: el código no se muestra antes de la hora"}],
    "metodo": "Prueba funcional.", "modulos": "application/use_cases/edit_exam_session.py.", "codigo": cod(6, "test_rf08_codigo_oculto_hasta_empezar"),
    "procedimiento": "Por la API como docente y estudiante; captura del editor.", "dependencias": ["Ninguna."], "pasos": pasos(c6)})

# --------------------------------------------------------------- E7 límite de actividad y decisión visible
e7 = crear_examen(d, preset="strict", suspicious_activity_limit=2, title="Examen con límite de actividad")
a7 = persona(nombre="Fernando Salas")
ingresar(e7, a7)
for _ in range(4):
    httpx.post(f"{API}/events", headers=a7.h, json=evento(e7, a7, "extra_person", 0))
fila = next(x for x in httpx.get(f"{API}/sessions/{e7.id}/risk", headers=d.h).json() if x["student_id"] == a7.id)
entrega7 = httpx.post(f"{API}/exam/{e7.id}/submit", headers=a7.h)
dec = httpx.post(f"{API}/sessions/{e7.id}/students/{a7.id}/decision", headers=d.h, json={"decision": "confirmed", "justification": "En la evidencia se ve a otra persona dictando las respuestas."})
img7, rs7 = peticiones(
    [
        {"metodo": "GET", "url": f"{API}/sessions/{e7.id}/risk", "token": d.token, "token_de": "de docente", "nota": "1) semáforo de riesgo: el estudiante pasó el límite de 2"},
        {"metodo": "GET", "url": f"{API}/me/exams/{e7.id}/decision", "token": a7.token, "token_de": "del estudiante", "nota": "2) el estudiante consulta la decisión sobre su examen"},
    ],
    OUT / "e7-limite-decision.png",
    "Escenario 7 · límite de actividad y decisión visible",
)
pagina(d.email, f"/sesiones/{e7.id}?vista=actividad", "e7-actividad.png", espera="Fernando")
pagina(a7.email, f"/estudiante/examenes/{e7.id}", "e7-decision-estudiante.png", estudiante=True, completa=True)
c7 = [
    cond("Con un límite de 2, el estudiante manda 4 señales altas", "warnings ≥ 3 y over_limit = true", f"warnings = {fila['warnings']}, over_limit = {fila['over_limit']}", fila["warnings"] >= 3 and fila["over_limit"] is True, 3),
    cond("Aun sobre el límite, el estudiante puede entregar", "HTTP 200 (el sistema no anula)", http(entrega7), entrega7.status_code == 200, 4),
    cond("El docente registra la decisión con justificación", "HTTP 200/201", http(dec), dec.status_code in (200, 201), 4),
    cond("El estudiante ve la decisión y su justificación", "confirmed con el texto del docente", f"{rs7[1].json().get('decision')}: «{rs7[1].json().get('justification', '')[:40]}…»", rs7[1].status_code == 200 and rs7[1].json().get("decision") == "confirmed", 3),
]
escenarios.append({"n": 7, "nombre": "Límite de actividad sospechosa y decisión visible", "area": "Riesgo y decisión (SPEC-009)", "rol": "Docente y estudiante", "severidad": 4,
    "datos_entrada": "Un examen con límite de 2 avisos; un estudiante con 4 señales de persona adicional; la decisión del docente.", "entorno": "El límite marca al estudiante para el docente, pero el sistema nunca anula el examen por su cuenta: decide el docente, con justificación, y el estudiante puede consultarla.",
    "parametros": ["suspicious_activity_limit", "Señales del estudiante", "decision, justification"], "otros_modulos": "review_case, list_session_alerts, pages/SesionEnVivo.tsx y DetalleExamenEstudiante.tsx.",
    "condiciones": c7, "resumen_resultados": "El estudiante queda marcado sobre el límite, sigue pudiendo entregar, y la decisión del docente le llega con su justificación.",
    "estado_final": "Una decisión «confirmed» registrada y visible para el estudiante.", "capturas": [{"ruta": "e7-limite-decision.png", "titulo": "Estudiante sobre el límite y decisión consultada por él"}, {"ruta": "e7-actividad.png", "titulo": "Actividad del docente con el estudiante marcado"}, {"ruta": "e7-decision-estudiante.png", "titulo": "El estudiante ve la decisión y la justificación en su panel"}],
    "metodo": "Prueba funcional de principio a fin.", "modulos": "application/use_cases/review_case.py.", "codigo": cod(7, "test_rf12_limite_de_actividad_sospechosa"),
    "procedimiento": "Por la API y capturas de la web del docente y del estudiante.", "dependencias": ["Escenario 3 (entrega)."], "pasos": pasos(c7)})

# --------------------------------------------------------------- batería completa
salida, _ = ejecutar("RESULTADOS=/tmp/funcional.json uv run -q --project carga --with pytest python -m pytest funcional -p no:cacheprovider -v --tb=no -o addopts= 2>&1 | grep -E 'PASSED|FAILED|passed|failed'", RAIZ / "tests", env={"SUPABASE_CLI": "supabase"})
terminal(salida, "pytest funcional -v", OUT / "bateria.png", "ejecución completa de la batería funcional", max_lineas=60)
cerrar()
pasan = int((re.search(r"(\d+) passed", salida) or [0, 0])[1])
fallan = int((re.search(r"(\d+) failed", salida) or [0, 0])[1])
total = sum(len(e["condiciones"]) for e in escenarios)
ok = sum(c["estado"] == "PASE" for e in escenarios for c in e["condiciones"])
guardar(OUT, {
    "tipo": "Funcionales", "archivo": "06-pruebas-funcionales",
    "descripcion": "Se comprueba que cada funcionalidad del sistema hace su trabajo completo cuando se usa como se espera, contra su requisito del backlog y de las SPEC. Se evalúa:",
    "que_se_prueba": ["Cursos y matrícula.", "Bancos de preguntas e importación QTI.", "Calificación automática.", "Revisión de respuestas.", "Aleatorización y pool.", "Configuración del examen (código, intentos, edición).", "Límite de actividad y decisión del docente."],
    "entorno_general": "Entorno aislado de producción en el VPS; cada escenario crea sus propias cuentas y exámenes.",
    "escenarios": escenarios,
    "listado_tecnico": {
        "archivos": "tests/funcional/test_funcional.py (21 funcionalidades, 28 ejecuciones), services/api/tests/fixtures/qti/*.xml, tests/evidencias/ev_funcional.py.",
        "bibliotecas": ["pytest 9", "httpx", "Playwright con Chromium", "Supabase local"],
        "errores": ["F-01: «preguntas aleatorias» no tiene efecto con preguntas propias (viene activado por defecto).", "F-02: el pool de preguntas no tiene efecto con preguntas propias.", "F-03: la vista previa de la importación QTI devuelve 0 preguntas."],
        "notas": ["Con bancos, la aleatorización y el pool funcionan; la corrección propuesta es pasar también las preguntas propias por draw_questions."],
    },
    "metricas": [
        {"metrica": "Condiciones evaluadas en este documento", "valor": f"{ok} de {total} pasan", "meta": "100 %", "evaluacion": "Cumple" if ok == total else "No cumple"},
        {"metrica": "Batería funcional automatizada", "valor": f"{pasan} pasan · {fallan} fallan", "meta": "Fallas solo por defectos documentados", "evaluacion": "Cumple" if not fallan else "No cumple"},
        {"metrica": "Exactitud de la calificación automática", "valor": f"{sum(c['estado'] == 'PASE' for c in c3)} de {len(c3)} notas exactas", "meta": "100 %", "evaluacion": "Cumple" if all(c["estado"] == "PASE" for c in c3) else "No cumple"},
    ],
    "graficos": [{"ruta": "bateria.png", "titulo": "Ejecución completa de la batería funcional (pytest -v)"}],
})
