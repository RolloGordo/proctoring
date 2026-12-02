"""Utilidades para producir las capturas de evidencia de los informes de pruebas.

Tres tipos de captura, todas de cosas reales:

- `terminal(...)`: la salida **real** de un comando (con sus colores ANSI) dibujada
  como una ventana de terminal. El comando se ejecuta aquí; no se escribe a mano.
- `codigo(...)`: un fragmento del archivo de prueba, con números de línea reales.
- `pagina(...)`: un navegador de verdad (Chromium) sobre la web, Swagger, Studio o Locust.
"""

from __future__ import annotations

import html
import os
import subprocess
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, Page, sync_playwright

ESTILO_TERMINAL = """
body{margin:0;background:#1f1f1f;font-family:'DejaVu Sans Mono',Consolas,monospace}
.v{width:%dpx;border-radius:8px;overflow:hidden;box-shadow:0 2px 12px #0006;margin:12px}
.b{background:#3a3a3a;color:#ddd;font:13px 'DejaVu Sans',sans-serif;padding:7px 12px;display:flex;gap:8px;align-items:center}
.b i{width:12px;height:12px;border-radius:50%%;display:inline-block}
pre{margin:0;background:#0c0c0c;color:#d0d0d0;padding:12px 14px;font-size:13px;line-height:1.35;white-space:pre-wrap;word-break:break-word}
.p{color:#7ec699}
"""

_pw = None
_browser: Browser | None = None


def navegador() -> Browser:
    global _pw, _browser
    if _browser is None:
        _pw = sync_playwright().start()
        _browser = _pw.chromium.launch(channel=os.environ.get("CANAL") or None, args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--lang=es-PE"])
    return _browser


def cerrar() -> None:
    global _pw, _browser
    if _browser:
        _browser.close()
        _pw.stop()  # type: ignore[union-attr]
        _browser = None


def _ansi_a_html(texto: str) -> str:
    from ansi2html import Ansi2HTMLConverter

    return Ansi2HTMLConverter(inline=True, scheme="xterm").convert(texto, full=False)


def ejecutar(cmd: str, cwd: str | Path, env: dict[str, str] | None = None, timeout: int = 1800) -> tuple[str, int]:
    """Corre el comando de verdad y devuelve su salida combinada y el código de salida."""
    e = {**os.environ, "FORCE_COLOR": "1", "PY_COLORS": "1", "TERM": "xterm-256color", **(env or {})}
    import shutil as _sh

    bash = _sh.which("bash") or "/bin/bash"
    r = subprocess.run([bash, "-lc", cmd], cwd=cwd, env=e, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return (r.stdout + r.stderr), r.returncode


def terminal(salida: str, comando: str, destino: Path, titulo: str = "bash", ancho: int = 1100, max_lineas: int = 60, prompt: str = "ubuntu@vps:~$") -> Path:
    """Dibuja la salida real de un comando como una ventana de terminal y la guarda como PNG."""
    lineas = salida.rstrip("\n").splitlines()
    if len(lineas) > max_lineas:
        lineas = lineas[:12] + [f"\x1b[2m… ({len(lineas) - max_lineas + 12} líneas intermedias omitidas en la captura; la salida completa queda en el anexo) …\x1b[0m"] + lineas[-(max_lineas - 13):]
    cuerpo = f'<span class="p">{html.escape(prompt)}</span> {html.escape(comando)}\n' + _ansi_a_html("\n".join(lineas))
    doc = (
        f"<html><head><meta charset=utf-8><style>{ESTILO_TERMINAL % ancho}</style></head><body>"
        f'<div class="v"><div class="b"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i>&nbsp;{html.escape(titulo)}</div><pre>{cuerpo}</pre></div></body></html>'
    )
    return _foto_html(doc, destino, ".v")


def codigo(archivo: Path, desde: int, hasta: int, destino: Path, raiz: Path) -> Path:
    """Fragmento real del archivo, resaltado y con sus números de línea."""
    from pygments import highlight
    from pygments.formatters import HtmlFormatter
    from pygments.lexers import get_lexer_for_filename

    texto = archivo.read_text(encoding="utf-8").splitlines()
    trozo = "\n".join(texto[desde - 1 : hasta])
    fmt = HtmlFormatter(linenos="table", linenostart=desde, style="github-dark", noclasses=True)
    cuerpo = highlight(trozo, get_lexer_for_filename(archivo.name), fmt)
    ruta = archivo.relative_to(raiz).as_posix()
    doc = (
        "<html><head><meta charset=utf-8><style>body{margin:0;background:#1f1f1f}"
        ".v{width:1100px;margin:12px;border-radius:8px;overflow:hidden;background:#0d1117}"
        ".b{background:#2d333b;color:#cdd9e5;font:13px 'DejaVu Sans',sans-serif;padding:7px 12px}"
        "pre{font-family:'DejaVu Sans Mono',monospace;font-size:12.5px;line-height:1.4;margin:0}"
        "td{padding:0 8px;vertical-align:top}.linenodiv pre{color:#6e7681}</style></head><body>"
        f'<div class="v"><div class="b">{html.escape(ruta)} · líneas {desde}–{hasta}</div>{cuerpo}</div></body></html>'
    )
    return _foto_html(doc, destino, ".v")


def _foto_html(doc: str, destino: Path, selector: str) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    p = navegador().new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=1.5)
    p.set_content(doc)
    p.locator(selector).screenshot(path=str(destino))
    p.close()
    return destino


def foto(page: Page, destino: Path, *, completa: bool = False, selector: str | None = None) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    if selector:
        page.locator(selector).first.screenshot(path=str(destino))
    else:
        page.screenshot(path=str(destino), full_page=completa)
    return destino


def resaltar(page: Page, selector: str, color: str = "#e11d48") -> None:
    """Marca con un recuadro el elemento que prueba el escenario (como en el ejemplo del docente)."""
    page.locator(selector).first.evaluate(f"e => {{ e.style.outline = '3px solid {color}'; e.style.outlineOffset = '3px'; }}")


def peticiones(llamadas: list[dict[str, Any]], destino: Path, titulo: str = "peticiones HTTP a la API") -> tuple[Path, list[Any]]:
    """Hace las peticiones de verdad y dibuja cada una como `curl` con su respuesta real.

    Cada llamada: {"metodo", "url", "token_de", "token", "json" o "contenido", "headers", "nota"}.
    El token se acorta en la imagen (es largo y de una cuenta de prueba local).
    """
    import json

    import httpx

    salto = " " + chr(92) + chr(10) + "     "
    bloques, respuestas = [], []
    for ll in llamadas:
        h = dict(ll.get("headers", {}))
        if ll.get("token"):
            h["Authorization"] = f"Bearer {ll['token']}"
        kw: dict[str, Any] = {}
        if "json" in ll:
            kw["json"] = ll["json"]
        if "contenido" in ll:
            kw["content"] = ll["contenido"]
        r = httpx.request(ll["metodo"], ll["url"], headers=h, timeout=30, **kw)
        respuestas.append(r)
        cmd = f"curl -X {ll['metodo']} {ll['url']}"
        if ll.get("token"):
            cmd += salto + f"-H 'Authorization: Bearer <token {ll.get('token_de', '')}>'"
        for k, v in ll.get("headers", {}).items():
            cmd += salto + f"-H '{k}: {v}'"
        if "json" in ll:
            cmd += salto + "-d '" + json.dumps(ll["json"], ensure_ascii=False) + "'"
        if "contenido" in ll:
            cmd += salto + f"--data-binary '{ll.get('contenido_de', 'archivo')}'"
        try:
            cuerpo = json.dumps(r.json(), ensure_ascii=False, indent=2)
        except Exception:  # noqa: BLE001
            cuerpo = r.text[:600]
        lineas = cuerpo.splitlines()
        if len(lineas) > 18:
            cuerpo = "\n".join(lineas[:16] + [f"  … ({len(lineas) - 16} líneas más)"])
        color = "32" if r.status_code < 300 else "33" if r.status_code < 500 else "31"
        nota = f"\x1b[36m# {ll['nota']}\x1b[0m\n" if ll.get("nota") else ""
        bloques.append(f"{nota}\x1b[1m$ {cmd}\x1b[0m\n\x1b[1;{color}mHTTP/1.1 {r.status_code} {r.reason_phrase}\x1b[0m\n{cuerpo}")
    return terminal_sin_prompt("\n\n".join(bloques), destino, titulo), respuestas


def terminal_sin_prompt(salida: str, destino: Path, titulo: str, ancho: int = 1100) -> Path:
    doc = (
        f"<html><head><meta charset=utf-8><style>{ESTILO_TERMINAL % ancho}</style></head><body>"
        f'<div class="v"><div class="b"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i>&nbsp;{html.escape(titulo)}</div><pre>{_ansi_a_html(salida)}</pre></div></body></html>'
    )
    return _foto_html(doc, destino, ".v")
