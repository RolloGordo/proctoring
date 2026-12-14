"""Pruebas de seguridad contra el entorno aislado (Supabase local + réplicas de la API).

Cada caso reproduce un ataque concreto (los encontraron los agentes exploratorios y la
revisión de la semana 13) y comprueba que ahora se bloquea. Dos frentes:

- **La base por PostgREST**, con el token real de un estudiante y la clave pública
  (lo que cualquiera tiene abriendo la web): solo debe poder **leer** las cinco tablas
  que usa Realtime y escribir diagnósticos. Todo lo demás pasa por la API.
- **La API**: matrícula con código, URLs de subida solo para matriculados, tokens
  falsos, límites de peticiones, registro público y validación de entradas.

    cd tests && uv run --project carga --with pytest python -m pytest seguridad -v
"""

from __future__ import annotations

import base64
import json
import sys
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import MARCA, V1, Persona, cliente, crear_examen, estado_supabase, ingresar, persona  # noqa: E402
from preparar import AUTH_LOCAL  # noqa: E402

REST = f"{AUTH_LOCAL}/rest/v1"
ANON = estado_supabase()["ANON_KEY"]

#: Lo que la base responde cuando el rol no tiene el permiso (grant) sobre la tabla.
DENEGADO = (401, 403)


def rest(p: Persona | None) -> dict[str, str]:
    token = p.token if p else ANON
    return {"apikey": ANON, "Authorization": f"Bearer {token}", "Prefer": "return=representation"}


def token_falso(sub: str) -> str:
    def enc(d: dict[str, object]) -> str:
        return base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()

    return enc({"alg": "HS256", "typ": "JWT"}) + "." + enc({"sub": sub, "role": "authenticated", "exp": 9999999999}) + ".firma-falsa"


@pytest.fixture(scope="module")
def c() -> Iterator[httpx.Client]:
    with cliente() as cli:
        yield cli


@pytest.fixture(scope="module")
def docente() -> Persona:
    return persona("teacher", "Docente Seguridad")


@pytest.fixture(scope="module")
def alumno() -> Persona:
    return persona(nombre="Alumna Seguridad")


# --------------------------------------------------------------------------- la base


@pytest.mark.parametrize(
    ("tabla", "fila"),
    [
        ("exam_sessions", lambda p: {"teacher_id": p.id, "title": "falso", "starts_at": datetime.now(UTC).isoformat(), "duration_minutes": 60, "access_code": "F" + uuid4().hex[:5].upper()}),
        ("session_participants", lambda p: {"session_id": str(uuid4()), "student_id": p.id}),
        ("decisions", lambda p: {"session_id": str(uuid4()), "student_id": p.id, "teacher_id": p.id, "decision": "confirmed", "justification": "decisión falsa del atacante"}),
        ("answers", lambda p: {"participant_id": str(uuid4()), "question_id": str(uuid4()), "text_answer": "x"}),
        ("events", lambda p: {"session_id": str(uuid4()), "student_id": p.id, "event_type": "focus_lost", "started_at": datetime.now(UTC).isoformat()}),
        ("courses", lambda p: {"teacher_id": p.id, "name": "curso falso"}),
        ("risk_scores", lambda p: {"session_id": str(uuid4()), "student_id": p.id, "score": 0}),
    ],
)
def test_sec01_estudiante_no_escribe_en_la_base(alumno: Persona, tabla: str, fila) -> None:  # type: ignore[no-untyped-def]
    """SEC-01 | Control de acceso (OWASP A01) | Un estudiante con su token real no puede insertar en ninguna tabla por PostgREST: no tiene el permiso (grant), así que ni llega a las políticas. Antes podía crear su propio examen y registrar decisiones falsas (AS-H01)."""
    r = httpx.post(f"{REST}/{tabla}", headers=rest(alumno), json=fila(alumno))
    assert r.status_code in DENEGADO, f"{tabla}: HTTP {r.status_code} {r.text[:200]}"


def test_sec02_estudiante_no_se_cambia_el_rol(alumno: Persona) -> None:
    """SEC-02 | Escalada de privilegios | Un estudiante no puede ponerse rol docente editando su perfil por PostgREST."""
    r = httpx.patch(f"{REST}/profiles", params={"id": f"eq.{alumno.id}"}, headers=rest(alumno), json={"role": "teacher"})
    assert r.status_code in DENEGADO, r.text
    yo = httpx.get(f"{REST}/profiles", params={"id": f"eq.{alumno.id}", "select": "role"}, headers=rest(alumno)).json()
    assert yo == [{"role": "student"}]


@pytest.mark.parametrize("tabla", ["answers", "questions", "question_options", "courses", "course_enrollments", "decisions", "reference_faces", "audio_analyses"])
def test_sec03_estudiante_no_lee_tablas_privadas(alumno: Persona, tabla: str) -> None:
    """SEC-03 | Exposición de datos (OWASP A01) | Las tablas que el cliente no usa no se leen por PostgREST: antes se veía qué respuesta era la correcta (AT-05) y las políticas de cursos entraban en recursión (AT-34)."""
    r = httpx.get(f"{REST}/{tabla}", params={"select": "*", "limit": "1"}, headers=rest(alumno))
    assert r.status_code in DENEGADO, f"{tabla}: HTTP {r.status_code} {r.text[:200]}"


@pytest.mark.parametrize("tabla", ["profiles", "exam_sessions", "events", "alerts"])
def test_sec04_sin_sesion_no_se_lee_nada(tabla: str) -> None:
    """SEC-04 | Exposición de datos | Con solo la clave pública (sin iniciar sesión) no se lee ninguna tabla."""
    r = httpx.get(f"{REST}/{tabla}", params={"select": "*", "limit": "1"}, headers=rest(None))
    assert r.status_code in DENEGADO or r.json() == [], f"{tabla}: HTTP {r.status_code} {r.text[:200]}"


def test_sec05_estudiante_no_ve_eventos_ajenos(docente: Persona) -> None:
    """SEC-05 | Aislamiento entre estudiantes | Lo que se le concede leer (eventos, para Realtime) lo filtra RLS: un estudiante no ve los eventos de otro."""
    e = crear_examen(docente)
    a, b = persona(), persona()
    ingresar(e, a)
    ingresar(e, b)
    with cliente() as c:
        r = c.post("/events", headers=a.h, json={"session_id": e.id, "student_id": a.id, "question_id": None, "event_type": "focus_lost", "started_at": (datetime.now(UTC) - timedelta(seconds=1)).isoformat(), "duration_ms": 1000, "metadata": {}})
        assert r.status_code in (200, 201, 202), r.text
    ajenos = httpx.get(f"{REST}/events", params={"session_id": f"eq.{e.id}", "student_id": f"eq.{a.id}", "select": "id"}, headers=rest(b))
    assert ajenos.status_code == 200 and ajenos.json() == []


# --------------------------------------------------------------------------- la API


def test_sec06_matricula_exige_el_codigo(c: httpx.Client, docente: Persona) -> None:
    """SEC-06 | Control de acceso | Matricularse con solo el id del examen (sin su código) se rechaza; con el código, entra (AT-09)."""
    e = crear_examen(docente)
    a = persona()
    sin = c.post(f"/exam/{e.id}/enroll", headers=a.h, json={"accepts_supervision": True})
    mal = c.post(f"/exam/{e.id}/enroll", headers=a.h, json={"accepts_supervision": True, "access_code": "ZZZZZZ"})
    con = c.post(f"/exam/{e.id}/enroll", headers=a.h, json={"accepts_supervision": True, "access_code": e.codigo.lower()})
    assert (sin.status_code, mal.status_code) == (403, 403)
    assert con.status_code in (200, 201), con.text


def test_sec07_subida_solo_para_matriculados(c: httpx.Client) -> None:
    """SEC-07 | Control de acceso | La URL firmada para subir evidencia solo se da a quien está matriculado en ese examen (AS-H03)."""
    ajeno = crear_examen(persona("teacher"))
    a = persona()
    r = c.post("/evidence/upload-url", headers=a.h, json={"session_id": ajeno.id, "student_id": a.id, "kind": "image", "extension": "jpg", "event_type": "extra_person"})
    assert r.status_code == 403, r.text


def test_sec08_token_falso_se_rechaza(c: httpx.Client, alumno: Persona) -> None:
    """SEC-08 | Autenticación (OWASP A07) | Un token con firma inventada, aunque lleve el id de un usuario real, recibe 401."""
    r = c.get("/me/exams", headers={"Authorization": f"Bearer {token_falso(alumno.id)}"})
    assert r.status_code == 401


def test_sec09_tokens_falsos_no_bloquean_a_otro(c: httpx.Client, docente: Persona) -> None:
    """SEC-09 | Denegación de servicio dirigida | Tokens falsos con el id de la víctima no agotan su límite de peticiones: se cuentan por IP, no por el `sub` sin verificar (AS-H07)."""
    e = crear_examen(docente)
    victima = persona(nombre="Víctima del límite")
    falsos = [c.post("/sessions/join", headers={"Authorization": f"Bearer {token_falso(victima.id)}"}, json={"access_code": "ZZZZ"}).status_code for _ in range(25)]
    real = c.post("/sessions/join", headers=victima.h, json={"access_code": e.codigo})
    assert real.status_code == 200, f"falsos {falsos}; víctima HTTP {real.status_code}"


def test_sec10_estudiante_no_usa_rutas_de_docente(c: httpx.Client, docente: Persona, alumno: Persona) -> None:
    """SEC-10 | Control de acceso por rol | Un estudiante no lista participantes, ni crea exámenes, ni registra decisiones."""
    e = crear_examen(docente)
    assert c.get(f"/sessions/{e.id}/participants", headers=alumno.h).status_code == 403
    assert c.post("/sessions", headers=alumno.h, json={"title": "Examen pirata", "starts_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat(), "duration_minutes": 60}).status_code == 403
    assert c.post(f"/sessions/{e.id}/students/{alumno.id}/decision", headers=alumno.h, json={"decision": "dismissed", "justification": "me absuelvo yo mismo"}).status_code in (403, 404)


def test_sec11_preguntas_sin_respuestas(c: httpx.Client, docente: Persona) -> None:
    """SEC-11 | Exposición de datos | Las preguntas que recibe el estudiante no llevan la respuesta correcta en ninguna forma."""
    e = crear_examen(docente)
    a = persona()
    ingresar(e, a)
    texto = c.get(f"/exam/{e.id}/questions", headers=a.h).text
    for campo in ("is_correct", "correct_numeric_answer", "correct_text_answer", "numeric_tolerance"):
        assert campo not in texto


# --------------------------------------------------------------------------- registro y entradas


def _cuenta(**cambios: object) -> dict[str, object]:
    # El código de estudiante es único en la base: uno fijo hacía fallar la segunda corrida contra la misma base.
    codigo = f"{uuid4().int % 10**9:09d}"
    return {"email": f"registro.{uuid4().hex[:8]}.{MARCA}@pruebas.test", "password": "clave segura 2026", "full_name": "Rosa María Quispe", "role": "student", "student_code": codigo, **cambios}


@pytest.mark.parametrize(
    ("cambios", "motivo"),
    [
        ({"password": "corta1"}, "contraseña de menos de 8"),
        ({"password": "solamenteletras"}, "contraseña sin números"),
        ({"full_name": "<script>alert(1)</script>"}, "nombre con HTML"),
        ({"full_name": "Ana"}, "nombre de una sola palabra"),
        ({"email": "no-es-correo"}, "correo inválido"),
        ({"role": "admin"}, "rol que no existe"),
        ({"is_admin": True}, "campo extra"),
        ({"student_code": "12ab"}, "código de estudiante con letras"),
    ],
)
def test_sec12_registro_valida_entradas(cambios: dict[str, object], motivo: str) -> None:
    """SEC-12 | Validación de entradas (OWASP A03) | El registro público rechaza cada entrada inválida con 400/422, nunca con 500 ni creando la cuenta."""
    r = httpx.post(f"{V1}/accounts", json=_cuenta(**cambios))
    assert r.status_code in (400, 422), f"{motivo}: HTTP {r.status_code} {r.text[:200]}"


def test_sec13_registro_no_duplica_ni_escala() -> None:
    """SEC-13 | Registro | Una cuenta nueva queda con el rol pedido (docente o estudiante), un correo repetido da 409, y el registro no devuelve tokens ni contraseñas."""
    cuerpo = _cuenta()
    r = httpx.post(f"{V1}/accounts", json=cuerpo)
    assert r.status_code == 201, r.text
    assert set(r.json()) == {"id", "email", "full_name", "role"} and r.json()["role"] == "student"
    otra = httpx.post(f"{V1}/accounts", json={**cuerpo, "email": cuerpo["email"].upper()})  # type: ignore[union-attr]
    assert otra.status_code == 409


@pytest.mark.parametrize("titulo", ["'; DROP TABLE exam_sessions; --", "Examen <img src=x onerror=alert(1)>", "Examen ${7*7} {{7*7}}"])
def test_sec14_textos_maliciosos_se_guardan_tal_cual(c: httpx.Client, docente: Persona, titulo: str) -> None:
    """SEC-14 | Inyección (OWASP A03) | Un título con SQL, HTML o plantillas se guarda como texto literal: ni error 500 ni interpretación."""
    r = c.post("/sessions", headers=docente.h, json={"title": titulo, "starts_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat(), "duration_minutes": 60, "entry_tolerance_minutes": 10})
    assert r.status_code == 201, r.text
    assert c.get(f"/sessions/{r.json()['id']}", headers=docente.h).json()["title"] == titulo


def test_sec15_examen_en_el_pasado_se_rechaza(c: httpx.Client, docente: Persona) -> None:
    """SEC-15 | Validación de entradas | No se crea un examen que empieza en el pasado, ni con duración o tolerancia fuera de rango."""
    base = {"title": "Examen de validación", "duration_minutes": 60, "entry_tolerance_minutes": 10, "starts_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat()}
    for cambio in ({"starts_at": (datetime.now(UTC) - timedelta(days=1)).isoformat()}, {"duration_minutes": 0}, {"duration_minutes": 301}, {"entry_tolerance_minutes": 61}, {"title": "!!!"}):
        r = c.post("/sessions", headers=docente.h, json={**base, **cambio})
        assert r.status_code in (400, 422), f"{cambio}: HTTP {r.status_code}"


def test_sec16_registro_tiene_limite(c: httpx.Client) -> None:
    """SEC-16 | Abuso automatizado | El registro público admite como mucho 20 intentos por minuto desde una misma IP; después responde 429 con Retry-After."""
    codigos = [httpx.post(f"{V1}/accounts", json=_cuenta(password="x")).status_code for _ in range(24)]
    assert 429 in codigos, codigos
    ultimo = httpx.post(f"{V1}/accounts", json=_cuenta(password="x"))
    assert ultimo.status_code == 429 and ultimo.headers.get("retry-after")
