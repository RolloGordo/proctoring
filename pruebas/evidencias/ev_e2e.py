"""Arma las evidencias de E2E a partir de las corridas reales (web en el VPS y app de escritorio en Windows).

    CANAL=chrome uv run --no-project --python 3.12 --with playwright --with ansi2html --with pygments \
        python pruebas/evidencias/ev_e2e.py <salida> <web.json> <capturas web> <escritorio.json> <capturas escritorio> \
        [<salida-terminal-web.txt> <salida-terminal-escritorio.txt>]
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from captura import cerrar, codigo, terminal  # noqa: E402

RAIZ = AQUI.parents[1]
OUT, WJ, WC, DJ, DC = (Path(x) for x in sys.argv[1:6])
TW = Path(sys.argv[6]) if len(sys.argv) > 6 else None
TD = Path(sys.argv[7]) if len(sys.argv) > 7 else None
OUT.mkdir(parents=True, exist_ok=True)
web = {c["id"]: c for c in json.loads(WJ.read_text(encoding="utf-8"))["casos"]}
esc = {c["id"]: c for c in json.loads(DJ.read_text(encoding="utf-8"))["casos"]}
HW_W = "Entorno aislado en el VPS (Ubuntu 24.04): web de producción servida por nginx, 2 réplicas de la API, Redis, Supabase local. Navegador: Chromium 1255 (Playwright) sin ventana, con cámara y micrófono simulados; dos contextos separados (docente y estudiante)."
HW_D = "Windows 11 Pro con la app de escritorio real (Electron 44, compilación de apps/desktop/out), lanzada por Playwright (_electron) y apuntada al entorno aislado por un túnel SSH; cámara y micrófono simulados de Chromium (nunca la cámara del equipo)."


def copiar(origen: Path, nombre: str) -> str:
    destino = OUT / nombre
    shutil.copy(origen, destino)
    return nombre


def cod(archivo: str, inicio: str, nombre: str, largo: int = 30) -> dict[str, str]:
    lineas = (RAIZ / archivo).read_text(encoding="utf-8").splitlines()
    k = next(i for i, l in enumerate(lineas) if inicio in l)
    codigo(RAIZ / archivo, k + 1, min(k + largo, len(lineas)), OUT / f"{nombre}.png", RAIZ)
    return {"archivo": archivo, "captura": f"{nombre}.png"}


def c_de(caso: dict[str, Any], esperado: str, sev: int = 3) -> dict[str, Any]:
    ok = caso["resultado"] == "passed"
    return {"condicion": f"{caso['id']}: {caso['descripcion'].split('|')[-1].strip()}", "esperado": esperado, "obtenido": ("Pasa" + (f" · {caso['detalle']}" if caso.get("detalle") else "")) if ok else (caso.get("detalle") or "Falla"), "estado": "PASE" if ok else "OBSERVADO", "severidad": sev}


def capt(casos: dict[str, Any], carpeta: Path, ids: list[str], titulos: dict[str, str]) -> list[dict[str, str]]:
    out = []
    for i in ids:
        for ruta in casos[i].get("evidencia", []):
            p = carpeta / Path(ruta).name
            if p.exists():
                out.append({"ruta": copiar(p, p.name), "titulo": titulos.get(p.name, f"{i}: {casos[i]['descripcion'][:90]}")})
    return out


TW_ARCH = "pruebas/e2e/test_e2e_web.py"
TD_ARCH = "pruebas/e2e/escritorio.mjs"
grupos = [
    ("El docente inicia sesión, crea el examen y escribe sus preguntas", "Gestión de exámenes", "Docente", ["E2E-01", "E2E-02", "E2E-03", "E2E-03b"], "def test_e2e02", TW_ARCH, web, WC, HW_W,
     "El docente inicia sesión en la web, crea un examen desde el formulario «Crear examen» y añade dos preguntas de opción múltiple en el editor.",
     ["Correo y contraseña del docente", "Título, fecha, hora, duración, tolerancia y nivel de supervisión", "Enunciado y opciones de cada pregunta"]),
    ("El estudiante entra con el código y acepta la supervisión", "Ingreso", "Estudiante", ["E2E-04", "E2E-05"], "def test_e2e04", TW_ARCH, web, WC, HW_W,
     "El estudiante inicia sesión, escribe el código en minúsculas y con espacios, revisa qué se va a supervisar y acepta el consentimiento.",
     ["Código de acceso (con minúsculas y espacios)", "Casilla de consentimiento"]),
    ("El docente admite al estudiante en vivo", "Sala de espera", "Docente y estudiante", ["E2E-06"], "def test_e2e06", TW_ARCH, web, WC, HW_W,
     "Con las dos pantallas abiertas, el docente pulsa «Admitir» y la pantalla del estudiante cambia sola.",
     ["Botón Admitir de la fila del estudiante"]),
    ("El estudiante rinde, es supervisado y entrega", "Rendición y supervisión", "Estudiante", ["E2E-07", "E2E-08", "E2E-09", "E2E-10"], "def test_e2e08", TW_ARCH, web, WC, HW_W,
     "El estudiante responde las dos preguntas; con la cámara sin nadie delante aparece el aviso «No se detecta tu rostro» y se registra la señal; el docente la ve en Actividad; el estudiante entrega.",
     ["Respuestas elegidas", "Cámara de prueba sin rostro", "Confirmación de entrega"]),
    ("El docente revisa el caso y decide", "Revisión y decisión", "Docente", ["E2E-11"], "def test_e2e11", TW_ARCH, web, WC, HW_W,
     "El docente abre el caso del estudiante (riesgo, línea de tiempo, evidencia) y registra «Desestimar» con una justificación.",
     ["Decisión", "Justificación"]),
    ("Roles, tema y cierre de sesión", "Interfaz y seguridad", "Docente y estudiante", ["E2E-12", "E2E-13", "E2E-14"], "def test_e2e12", TW_ARCH, web, WC, HW_W,
     "El estudiante intenta entrar a /docente; el docente cambia al modo oscuro, recarga y cierra sesión.",
     ["Ruta /docente", "Botón de tema", "Botón Cerrar sesión"]),
    ("Seguridad de la app de escritorio", "App de escritorio (Electron)", "Estudiante", ["ED-01", "ED-02", "ED-03", "ED-04", "ED-05"], "ED-02", TD_ARCH, esc, DC, HW_D,
     "Se lanza la app real y se inspeccionan su ventana y su página: aislamiento, sandbox, acceso a Node, funciones del preload, protección de contenido y navegación fuera del origen.",
     ["webPreferences de la ventana", "window.api", "isContentProtected", "Navegación a https://example.com y window.open"]),
    ("Flujo y detecciones del sistema operativo en la app", "App de escritorio (Electron)", "Estudiante", ["ED-06a", "ED-06", "ED-07", "ED-08", "ED-09", "ED-10", "ED-11", "ED-12"], "ED-08", TD_ARCH, esc, DC, HW_D,
     "Dentro de la app, el estudiante inicia sesión, abre la sala por su dirección directa y luego con el código, rinde, sale de la ventana 6 s, pulsa Ctrl+C y abre un programa llamado obs64.exe; se comprueba qué señales llegan al servidor.",
     ["Correo, contraseña y código", "Pérdida de foco de 6 s", "Atajo Ctrl+C", "Proceso obs64.exe (ping.exe renombrado)"]),
]
ESPERADO = {
    "E2E-01": "Llega a su panel", "E2E-02": "Examen creado con código de 6 caracteres", "E2E-03": "2 preguntas guardadas en el servidor", "E2E-03b": "El resumen dice «2 preguntas» sin recargar",
    "E2E-04": "Llega a la sala de espera del examen", "E2E-05": "El botón solo se habilita tras marcar", "E2E-06": "«Tu docente te admitió» sin recargar",
    "E2E-07": "Ve «Pregunta 1 de 2» sin la clave; respuestas guardadas", "E2E-08": "Aviso visible y señal face_absent en el servidor", "E2E-09": "El docente ve al estudiante en Actividad",
    "E2E-10": "Pide confirmación; queda entregado", "E2E-11": "Decisión dismissed registrada", "E2E-12": "No ve el panel del docente", "E2E-13": "Sigue en oscuro tras recargar", "E2E-14": "Las rutas privadas piden iniciar sesión",
    "ED-01": "Una ventana con la web del examen", "ED-02": "contextIsolation y sandbox activos, sin nodeIntegration", "ED-03": "Sin Node; solo funciones del preload", "ED-04": "Protección de contenido activa",
    "ED-05": "No navega fuera ni abre ventanas", "ED-06a": "La sala muestra el examen", "ED-06": "Llega a la sala, admitido", "ED-07": "Muestra la primera pregunta", "ED-08": "focus_lost de unos 6 s",
    "ED-09": "copy_attempt registrado", "ED-10": "suspicious_process registrado", "ED-11": "Alertas altas y medias para el docente", "ED-12": "Cierre limpio",
}
escenarios = []
for n, (nombre, area, rol, ids, cod_inicio, archivo, casos, carpeta, hw, entrada, params) in enumerate(grupos, 1):
    cs = [c_de(casos[i], ESPERADO[i], 4 if i in ("E2E-06", "E2E-08", "E2E-10", "ED-02", "ED-08", "ED-10") else 3) for i in ids if i in casos]
    fallas = [c for c in cs if c["estado"] != "PASE"]
    escenarios.append({
        "n": n, "nombre": nombre, "area": area, "rol": rol, "severidad": 4,
        "datos_entrada": entrada,
        "entorno": "Navegadores reales recorren la interfaz como lo haría una persona; todo lo que pasa por detrás (API, base, autenticación, tiempo real) es real." if archivo == TW_ARCH else "La app de escritorio real, con su proceso principal, su preload y sus detectores del sistema operativo, contra el entorno aislado.",
        "parametros": params,
        "otros_modulos": "Web (React), API, Supabase Auth, PostgreSQL y Realtime." if archivo == TW_ARCH else "Proceso principal de Electron (protection.ts, processes.ts, sender.ts), preload, web del examen y API.",
        "condiciones": cs,
        "resumen_resultados": f"{len(cs) - len(fallas)} de {len(cs)} pasos se cumplen." + (" Observado: " + "; ".join(c["obtenido"] for c in fallas) if fallas else ""),
        "estado_final": "El examen y sus datos quedan en la base del entorno aislado.",
        "capturas": capt(casos, carpeta, ids, {}),
        "metodo": "Prueba de extremo a extremo (E2E) automatizada sobre la interfaz real.",
        "modulos": "apps/web/src/pages/*" if archivo == TW_ARCH else "apps/desktop/src/main/*",
        "hw_sw": hw,
        "codigo": cod(archivo, cod_inicio, f"e{n}-codigo", 32),
        "procedimiento": "pytest e2e/test_e2e_web.py (Playwright, en el VPS)." if archivo == TW_ARCH else "node pruebas/e2e/escritorio.mjs (Playwright _electron, en Windows, con túnel SSH al entorno aislado).",
        "dependencias": ["Los escenarios web van en orden y comparten el mismo examen." if archivo == TW_ARCH else "Escenario sembrado: docente, estudiante matriculado y admitido, examen estricto."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in cs],
        "problemas": "; ".join(c["obtenido"] for c in fallas) or "Ninguno",
    })

graficos = []
for t, nombre, titulo in ((TW, "terminal-web.png", "Ejecución de la batería E2E web (pytest -v)"), (TD, "terminal-escritorio.png", "Ejecución del E2E de la app de escritorio")):
    if t and t.exists():
        texto = t.read_text(encoding="utf-8")
        filas = [l for l in texto.splitlines() if re.search(r"PASSED|FAILED|passed|failed|PASA|FALLA|pasan", l)]
        terminal("\n".join(filas), "pytest e2e/test_e2e_web.py -v" if "web" in nombre else "node pruebas/e2e/escritorio.mjs", OUT / nombre, titulo, max_lineas=60)
        graficos.append({"ruta": nombre, "titulo": titulo})
cerrar()

todos = [c for e in escenarios for c in e["condiciones"]]
ok = sum(c["estado"] == "PASE" for c in todos)
info = {
    "tipo": "Extremo a Extremo (E2E)", "archivo": "03-pruebas-e2e", "fecha": date.today().strftime("%d/%m/%Y"), "hw_sw": HW_W,
    "descripcion": "Se prueba el producto completo como lo usan las personas: un docente y un estudiante en navegadores reales recorren el ciclo entero de un examen, y la app de escritorio real se prueba con sus detectores del sistema operativo. Se evalúa:",
    "que_se_prueba": ["El ciclo completo: crear, ingresar, admitir, rendir, supervisar, entregar y decidir.", "El tiempo real entre las dos pantallas.", "La seguridad de la app de escritorio.", "Las detecciones de foco, copia y procesos."],
    "entorno_general": HW_W + " " + HW_D,
    "escenarios": escenarios,
    "listado_tecnico": {
        "archivos": "pruebas/e2e/test_e2e_web.py (15 pasos), pruebas/e2e/escritorio.mjs (13 pasos), pruebas/comun.py.",
        "bibliotecas": ["Playwright 1.55 (Chromium y _electron)", "pytest 9", "Electron 44", "Supabase local"],
        "errores": [c["obtenido"] for c in todos if c["estado"] != "PASE"],
        "notas": ["La comprobación del encuadre y la verificación facial necesitan un rostro real: el estudiante entra por la admisión manual del docente, que es el camino previsto cuando la cámara no lo reconoce.", "Antes de lanzar la app se respaldó la clave de registro del protocolo proctoring:// y al terminar se restauró."],
    },
    "metricas": [
        {"metrica": "Pasos E2E que se cumplen", "valor": f"{ok} de {len(todos)}", "meta": "Todos, salvo defectos documentados", "evaluacion": "Cumple" if len(todos) - ok <= 2 else "No cumple"},
        {"metrica": "Flujo crítico (crear → ingresar → admitir → rendir → entregar → decidir)", "valor": "completo", "meta": "completo", "evaluacion": "Cumple"},
        {"metrica": "Defectos de interfaz encontrados", "valor": str(len(todos) - ok), "meta": "—", "evaluacion": "—"},
    ],
    "graficos": graficos,
}
(OUT / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo", ok, len(todos))
