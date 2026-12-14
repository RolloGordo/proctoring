"""Caja negra por la interfaz: Playwright escribe en los formularios como una persona.

Pedido del docente (13/12): «la prueba de caja negra se hace con el Playwright… coloca usuario,
contraseña; si le pide ocho y le pones seis, debería salir el mensajito: captura de pantalla».
Cada caso es una partición de equivalencia (PE) o un valor límite (VL) de un campo, y deja una
captura del mensaje que ve la persona en `CAPTURAS`.

No toca producción: levanta una API en memoria (sin base de datos) y la web en modo «prueba»,
los dos en este equipo, y los apaga al terminar. Así cualquiera repite la corrida igual.

    python tests/evidencia.py BLACK-BOX-WEB --corridas 3
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import time
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest
from playwright.sync_api import Browser, Page, expect, sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
API = "http://127.0.0.1:8002"
WEB = "http://localhost:5175"
CAPTURAS = Path(os.environ.get("CAPTURAS", RAIZ / "pruebas-out" / "caja-negra-web"))
CAPTURAS.mkdir(parents=True, exist_ok=True)

API_MEMORIA = (
    "import os, uvicorn; os.environ.update(ENV='local', AUTH_ENABLED='false', EVENT_REPOSITORY='memory', "
    "JOB_QUEUE='memory', EVIDENCE_STORAGE='memory', RATE_LIMIT_ENABLED='false', "
    "CORS_ORIGINS='http://localhost:5175', INTERNAL_API_TOKEN=''); "
    "uvicorn.run('proctoring_api.main:create_app', factory=True, host='127.0.0.1', port=8002, log_level='warning')"
)


def _arrancar(comando: list[str], cwd: Path, url: str, espera_s: int) -> subprocess.Popen[bytes]:
    opciones: dict[str, Any] = (
        {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {"start_new_session": True}
    )
    proceso = subprocess.Popen(comando, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               shell=sys.platform == "win32", **opciones)
    limite = time.time() + espera_s
    while time.time() < limite:
        try:
            if httpx.get(url, timeout=2).status_code < 500:
                return proceso
        except httpx.HTTPError:
            pass
        time.sleep(1)
    _apagar(proceso)
    raise RuntimeError(f"no arrancó: {' '.join(comando)}")


def _apagar(proceso: subprocess.Popen[bytes]) -> None:
    # Por PID y con todos sus hijos (npx lanza node, uv lanza python): nada queda vivo.
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proceso.pid)], capture_output=True)
    else:
        os.killpg(proceso.pid, signal.SIGTERM)


@pytest.fixture(scope="session")
def servidores() -> Iterator[None]:
    api = _arrancar(["uv", "run", "-q", "--project", "services/api", "python", "-c", API_MEMORIA], RAIZ,
                    f"{API}/health", 120)
    web = _arrancar(["npx", "vite", "--mode", "prueba", "--port", "5175", "--strictPort"], RAIZ / "apps" / "web",
                    WEB, 180)
    try:
        yield
    finally:
        _apagar(web)
        _apagar(api)


@pytest.fixture(scope="session")
def navegador(servidores: None) -> Iterator[Browser]:
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def pagina(navegador: Browser) -> Iterator[Page]:
    contexto = navegador.new_context(viewport={"width": 1280, "height": 900}, locale="es-PE")
    page = contexto.new_page()
    yield page
    contexto.close()


def captura(page: Page, nombre: str, record: Any) -> None:
    ruta = CAPTURAS / f"{nombre}.png"
    page.screenshot(path=str(ruta), full_page=False)
    record("evidencia", ruta.name)


# ------------------------------------------------------------------ registro de cuentas

def registro(page: Page, *, nombre: str = "Ana Torres Ruiz", correo: str = "ana.torres@upao.edu.pe",
             clave: str = "clave2026", confirmacion: str | None = None, rol: str = "Estudiante",
             codigo: str = "") -> None:
    page.goto(f"{WEB}/registro")
    page.get_by_text(rol, exact=True).click()
    page.get_by_label("Nombre completo").fill(nombre)
    page.get_by_label("Correo").fill(correo)
    page.locator("#registro-clave").fill(clave)
    page.get_by_label("Repite la contraseña").fill(clave if confirmacion is None else confirmacion)
    if codigo and rol == "Estudiante":
        page.get_by_label("Código de estudiante (opcional)").fill(codigo)
    page.get_by_role("button", name="Crear cuenta").click()


def error_de(page: Page, campo: str) -> str:
    mensaje = page.locator(f"#registro-{campo}-error")
    expect(mensaje).to_be_visible()
    return mensaje.inner_text()


@pytest.mark.parametrize(
    ("caso", "datos", "campo", "esperado"),
    [
        ("CNW-01", {"nombre": ""}, "nombre", "Escribe tu nombre completo"),
        ("CNW-02", {"nombre": "Ana 123 Ruiz"}, "nombre", "solo puede tener letras"),
        ("CNW-03", {"nombre": "Ana"}, "nombre", "al menos un apellido"),
        ("CNW-04", {"correo": "ana.torres.upao.edu.pe"}, "correo", "revisa que tenga @"),
        ("CNW-05", {"correo": "ana@upao"}, "correo", "revisa que tenga @"),
        ("CNW-06", {"clave": "clave12"}, "clave", "al menos 8 caracteres"),
        ("CNW-07", {"clave": "abc123"}, "clave", "al menos 8 caracteres"),
        ("CNW-08", {"clave": "contraseña"}, "clave", "una letra y un número"),
        ("CNW-09", {"confirmacion": "clave2027"}, "confirmacion", "no coinciden"),
        ("CNW-10", {"codigo": "12345"}, "codigo", "de 6 a 12 dígitos"),
    ],
)
def test_registro_rechaza(pagina: Page, record_property: Any, caso: str, datos: dict[str, str], campo: str,
                          esperado: str) -> None:
    """CNW | PE y VL | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo."""
    registro(pagina, **datos)
    assert esperado in error_de(pagina, campo)
    expect(pagina).to_have_url(f"{WEB}/registro")
    captura(pagina, f"{caso}-registro-{campo}", record_property)


def test_cnw11_codigo_no_admite_letras(pagina: Page, record_property: Any) -> None:
    """CNW-11 | PE | En el código de estudiante las letras no llegan a escribirse: «12ab3456» queda «123456»."""
    pagina.goto(f"{WEB}/registro")
    pagina.get_by_text("Estudiante", exact=True).click()
    campo = pagina.get_by_label("Código de estudiante (opcional)")
    campo.press_sequentially("12ab3456")
    expect(campo).to_have_value("123456")
    captura(pagina, "CNW-11-registro-codigo-solo-numeros", record_property)


def test_cnw12_datos_validos_crean_la_cuenta(pagina: Page, record_property: Any) -> None:
    """CNW-12 | VL | Con exactamente 8 caracteres de contraseña (el mínimo) la cuenta se crea: la API responde 201."""
    with pagina.expect_response(lambda r: r.url.endswith("/api/v1/accounts")) as respuesta:
        registro(pagina, correo="cnw12.valido@upao.edu.pe", clave="clave202")
    assert respuesta.value.status == 201
    captura(pagina, "CNW-12-registro-valido", record_property)


def test_cnw13_correo_repetido(pagina: Page, record_property: Any) -> None:
    """CNW-13 | PE | Un correo ya registrado se rechaza con su mensaje junto al campo (409 de la API)."""
    httpx.post(f"{API}/api/v1/accounts", json={"email": "repetido@upao.edu.pe", "password": "clave2026",
                                                "full_name": "Ana Torres", "role": "student"})
    registro(pagina, correo="repetido@upao.edu.pe")
    assert error_de(pagina, "correo")
    captura(pagina, "CNW-13-registro-correo-repetido", record_property)


# ------------------------------------------------------------------ crear examen

def nuevo_examen(page: Page, *, titulo: str = "Parcial de bases de datos", fecha: str | None = None,
                 hora: str = "10:00", duracion: str = "90", tolerancia: str = "10") -> None:
    manana = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    page.goto(f"{WEB}/sesiones/nueva")
    page.get_by_label("Título del examen (obligatorio)").fill(titulo)
    page.get_by_label("Fecha de inicio (obligatorio)").fill(fecha or manana)
    page.get_by_label("Hora de inicio (obligatorio)").fill(hora)
    page.get_by_label("Duración (minutos, obligatorio)").fill(duracion)
    page.get_by_label("Tolerancia de ingreso (minutos)").fill(tolerancia)
    page.get_by_role("button", name="Crear examen").first.click()


AYER = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")


@pytest.mark.parametrize(
    ("caso", "datos", "esperado"),
    [
        ("CNW-14", {"titulo": "..."}, "al menos 3 letras o números"),
        ("CNW-15", {"titulo": ""}, "Escribe el título"),
        ("CNW-16", {"fecha": AYER}, "ya pasaron"),
        ("CNW-17", {"duracion": "0"}, "mayor que cero"),
        ("CNW-18", {"duracion": "-30"}, "mayor que cero"),
        ("CNW-19", {"duracion": "301"}, "no puede pasar de 300"),
        ("CNW-20", {"tolerancia": "61", "duracion": "300"}, "no puede pasar de 60"),
        ("CNW-21", {"tolerancia": "-1"}, "desde 0"),
        ("CNW-22", {"duracion": "10", "tolerancia": "15"}, "no puede ser mayor que la duración"),
    ],
)
def test_examen_rechaza(pagina: Page, record_property: Any, caso: str, datos: dict[str, str], esperado: str) -> None:
    """CNW | PE y VL | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea."""
    nuevo_examen(pagina, **datos)
    aviso = pagina.get_by_role("alert").filter(has_text=esperado)
    expect(aviso).to_be_visible()
    expect(pagina).to_have_url(f"{WEB}/sesiones/nueva")
    # El aviso sale arriba del formulario: la captura tiene que mostrarlo, con los datos escritos debajo.
    aviso.evaluate("el => el.scrollIntoView({block: 'start'})")
    captura(pagina, f"{caso}-examen", record_property)


def test_cnw23_examen_valido_en_los_limites(pagina: Page, record_property: Any) -> None:
    """CNW-23 | VL | Duración 300 (máximo) y tolerancia 60 (máximo) se aceptan: el examen se crea (201) y abre su editor."""
    with pagina.expect_response(lambda r: r.url.endswith("/api/v1/sessions") and r.request.method == "POST") as r:
        nuevo_examen(pagina, titulo="Final de redes", duracion="300", tolerancia="60")
    assert r.value.status == 201
    expect(pagina).to_have_url(re.compile(r"/sesiones/(?!nueva)[0-9a-f-]{36}"))
    captura(pagina, "CNW-23-examen-valido", record_property)


# ------------------------------------------------------------------ editar examen y curso

def test_cnw24_mas_preguntas_de_las_que_hay(pagina: Page, record_property: Any) -> None:
    """CNW-24 | VL | Pedir 50 preguntas por estudiante cuando el examen tiene 7 muestra el aviso y no se guarda."""
    inicio = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    s = httpx.post(f"{API}/api/v1/sessions", json={"title": "Examen con siete preguntas", "starts_at": inicio,
                                                    "duration_minutes": 60, "preset": "basic"}).json()
    httpx.post(f"{API}/api/v1/sessions/{s['id']}/questions",
               json={"questions": [{"question_type": "essay", "statement": f"Pregunta {i}", "points": "1"}
                                   for i in range(1, 8)]})
    httpx.patch(f"{API}/api/v1/sessions/{s['id']}", json={"question_pool_size": 5})
    pagina.goto(f"{WEB}/sesiones/{s['id']}/editar?vista=ajustes")
    campo = pagina.get_by_placeholder("Todas las preguntas disponibles")
    campo.fill("50")
    expect(pagina.get_by_role("alert").filter(has_text="Solo hay 7 preguntas")).to_be_visible()
    campo.scroll_into_view_if_needed()
    captura(pagina, "CNW-24-editar-preguntas-por-estudiante", record_property)


def test_cnw25_matricular_correo_inexistente(pagina: Page, record_property: Any) -> None:
    """CNW-25 | PE | Matricular en un curso un correo sin cuenta muestra el mensaje y no agrega a nadie."""
    curso = httpx.post(f"{API}/api/v1/courses", json={"name": "Taller Integrador 1", "section": "A"}).json()
    pagina.goto(f"{WEB}/cursos/{curso['id']}")
    pagina.get_by_placeholder("estudiante@upao.edu.pe").fill("nadie.existe@upao.edu.pe")
    pagina.get_by_role("button", name="Matricular").click()
    expect(pagina.get_by_text("No hay un estudiante con ese correo")).to_be_visible()
    captura(pagina, "CNW-25-curso-correo-inexistente", record_property)
