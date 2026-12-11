"""Piezas comunes de los scripts de evidencia (corren en el VPS, contra el entorno aislado)."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

from captura import codigo, navegador  # noqa: E402
from comun import V1  # noqa: E402
from preparar import CONTRASENA  # noqa: E402

WEB = "http://localhost:5173"
API = V1
STUDIO = "http://localhost:54323"
HW_SW = (
    "Servidor de pruebas: VPS Contabo (6 vCPU, 12 GB RAM, Ubuntu 24.04, Docker 28) con un entorno aislado de producción: "
    "Supabase local (PostgreSQL 17, Auth, Storage, Realtime, Studio) con las 23 migraciones del proyecto, 2 réplicas de la API "
    "(Python 3.12, FastAPI) detrás de nginx, Redis 7 y 2 workers de IA con la misma imagen que producción. Navegador: Chromium "
    "(Playwright) con cámara y micrófono simulados. Equipo del tester: Windows 11, conexión por túnel SSH."
)


def cond(condicion: str, esperado: str, obtenido: str, ok: bool, severidad: int = 3, comentario: str = "") -> dict[str, Any]:
    return {"condicion": condicion, "esperado": esperado, "obtenido": obtenido, "estado": "PASE" if ok else "OBSERVADO", "severidad": severidad, "comentario": comentario}


def http(r: Any) -> str:
    """Texto corto de una respuesta real: código y detalle."""
    try:
        cuerpo = r.json()
        det = cuerpo.get("detail") if isinstance(cuerpo, dict) else None
        if isinstance(det, list):
            det = det[0].get("msg")
    except Exception:  # noqa: BLE001
        det = None
    return f"HTTP {r.status_code}" + (f": «{str(det)[:110]}»" if det else "")


def captura_codigo(archivo: str, desde: int, hasta: int, carpeta: Path, nombre: str) -> dict[str, str]:
    ruta = carpeta / f"{nombre}.png"
    codigo(RAIZ / archivo, desde, hasta, ruta, RAIZ)
    return {"archivo": archivo, "captura": ruta.name}


def lineas_de(archivo: str, inicio: str) -> tuple[int, int]:
    """Rango de líneas de una función de prueba (con sus decoradores), para capturar su código real."""
    lineas = (RAIZ / archivo).read_text(encoding="utf-8").splitlines()
    k = next(n for n, l in enumerate(lineas) if l.startswith(inicio))
    desde = k
    while desde > 0 and (lineas[desde - 1].startswith(("@", " ", ")", "]")) and lineas[desde - 1].strip()):
        desde -= 1
    fin = k + 1
    while fin < len(lineas) and not lineas[fin].startswith(("def ", "@", "class ", "# ---", "# ===")):
        fin += 1
    while fin > k and not lineas[fin - 1].strip():
        fin -= 1
    return desde + 1, min(fin, desde + 48)


def guardar(carpeta: Path, info: dict[str, Any]) -> None:
    info.setdefault("fecha", date.today().strftime("%d/%m/%Y"))
    info.setdefault("hw_sw", HW_SW)
    (carpeta / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print("escrito", carpeta / "escenarios.json")


def iniciar_sesion(page: Any, email: str) -> None:
    page.goto(f"{WEB}/login")
    page.locator('input[type="email"]').fill(email)
    page.locator('input[type="password"]').fill(CONTRASENA)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_url(lambda u: "/login" not in u, timeout=30_000)


def contexto(estudiante: bool = False, oscuro: bool = False) -> Any:
    ctx = navegador().new_context(
        viewport={"width": 1366, "height": 820},
        locale="es-PE",
        permissions=["camera", "microphone"] if estudiante else [],
        color_scheme="dark" if oscuro else "light",
        device_scale_factor=1,
    )
    if estudiante:
        ctx.add_init_script("window.api = { setAuthSession: async () => {} };")
    return ctx
