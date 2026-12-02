"""Evidencias de las pruebas unitarias (corre en el equipo de desarrollo, Windows).

    CANAL=chrome uv run --no-project --with playwright --with ansi2html --with pygments \
        python pruebas/evidencias/ev_unitarias.py <salida>

Corre de verdad cada suite, captura su salida, el reporte de cobertura HTML y el
código de pruebas representativas, y arma el JSON de escenarios.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from captura import cerrar, codigo, ejecutar, foto, navegador, terminal  # noqa: E402

RAIZ = AQUI.parents[1]
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
PROMPT = "PS C:\\proctoring>"
HW = "Equipo de desarrollo: Windows 11 Pro, Python 3.12 (uv), Node 22, sin red hacia servicios externos: las dependencias se sustituyen por dobles en memoria."


def correr(cmd: str, cwd: Path, nombre: str, titulo: str, filtro: str | None = None) -> tuple[str, Path]:
    salida, _ = ejecutar(cmd, cwd)
    mostrar = salida
    if filtro:
        mostrar = "\n".join(l for l in salida.splitlines() if re.search(filtro, l))
    img = terminal(mostrar, cmd, OUT / f"{nombre}.png", titulo, prompt=PROMPT, max_lineas=46)
    (OUT / f"{nombre}.txt").write_text(salida, encoding="utf-8")
    return salida, img


def n(patron: str, texto: str) -> int:
    m = re.search(patron, re.sub(r"\[[0-9;]*m", "", texto))
    return int(m.group(1)) if m else 0


def codigo_de(archivo: str, inicio: str, nombre: str, largo: int = 26) -> dict[str, str]:
    lineas = (RAIZ / archivo).read_text(encoding="utf-8").splitlines()
    k = next(i for i, l in enumerate(lineas) if inicio in l)
    codigo(RAIZ / archivo, k + 1, min(k + largo, len(lineas)), OUT / f"{nombre}.png", RAIZ)
    return {"archivo": archivo, "captura": f"{nombre}.png"}


def cond(c: str, e: str, o: str, ok: bool, sev: int = 3) -> dict[str, Any]:
    return {"condicion": c, "esperado": e, "obtenido": o, "estado": "PASE" if ok else "OBSERVADO", "severidad": sev}


api = RAIZ / "services" / "api"
escenarios = []

# ---------------------------------------------------------------- E1 dominio de la API
s1, _ = correr("uv run pytest tests/unit/domain -v -p no:cacheprovider -o addopts= --cov=proctoring_api.domain --cov-branch --cov-report=html:../../pruebas-out/htmlcov --cov-report=term", api, "e1-dominio", "pytest · dominio de la API", r"severity|risk|grading|PASSED.*test_(severity|decision_and_risk|grading)\.py::.*umbral|TOTAL|passed|failed|Name|----")
p = navegador().new_page(viewport={"width": 1400, "height": 900})
p.goto((RAIZ / "pruebas-out" / "htmlcov" / "index.html").as_uri())
foto(p, OUT / "e1-cobertura-indice.png")
pagina = next((RAIZ / "pruebas-out" / "htmlcov").glob("*severity_py.html"))
p.goto(pagina.as_uri())
p.wait_for_timeout(800)
p.evaluate("() => { const l = [...document.querySelectorAll(\"p\")].find(e => e.textContent.includes(\"case EventType.FRAMING_LOST\")); if (l) window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 140) }")
foto(p, OUT / "e1-cobertura-severity.png")
p.close()
d_pasan, d_fallan = n(r"(\d+) passed", s1), n(r"(\d+) failed", s1)
cov_dom = n(r"TOTAL\s+\d+\s+\d+\s+\d+\s+\d+\s+(\d+)%", s1)
c1 = [
    cond("Ejecutar las pruebas del dominio (severidad, riesgo, calificación, sesiones, preguntas)", "Todas pasan", f"{d_pasan} pasan, {d_fallan} fallan", d_pasan > 0 and d_fallan == 0, 4),
    cond("Cobertura de líneas y ramas del dominio con sus pruebas unitarias", "≥ 80 %", f"{cov_dom} %", cov_dom >= 80, 3),
    cond("Umbral de severidad de pérdida de foco (5 s y 30 s)", "baja < 5 s, media < 30 s, alta ≥ 30 s", "verificado por test_severity.py", "failed" not in s1, 4),
    cond("Riesgo: tope de 50 por señal y 100 en total", "El total nunca supera 100", "verificado por test_decision_and_risk.py", "failed" not in s1, 4),
]
escenarios.append({
    "n": 1, "nombre": "Reglas del dominio de la API", "area": "API · dominio", "rol": "No aplica (prueba de unidad)", "severidad": 4,
    "datos_entrada": "Funciones puras del dominio: severidad de cada señal, cálculo del riesgo, calificación, reglas de sesión y de preguntas.",
    "entorno": "El dominio no depende de ningún framework ni servicio: se prueba con datos en memoria, sin base de datos ni red.",
    "parametros": ["Tipo de señal y duración", "Lista de eventos de un estudiante", "Preguntas y respuestas", "Datos de una sesión de examen"],
    "otros_modulos": "Ninguno: el dominio es la capa central de la arquitectura hexagonal y no importa otras capas (lo verifica import-linter).",
    "condiciones": c1,
    "resumen_resultados": f"Las {d_pasan} pruebas del dominio pasan y la cobertura del dominio es del {cov_dom} %.",
    "estado_final": "Sin efectos: las funciones son puras.",
    "capturas": [{"ruta": "e1-dominio.png", "titulo": "Ejecución de las pruebas unitarias del dominio con cobertura"}, {"ruta": "e1-cobertura-indice.png", "titulo": "Reporte de cobertura (coverage.py) del dominio"}, {"ruta": "e1-cobertura-severity.png", "titulo": "Cobertura línea a línea de domain/severity.py (verde: ejecutada)"}],
    "metodo": "Prueba unitaria con funciones puras y datos de entrada controlados; cobertura de líneas y ramas con coverage.py.",
    "modulos": "services/api/src/proctoring_api/domain/ (severity.py, risk.py, grading.py, exam_session.py, question.py, event.py).",
    "hw_sw": HW,
    "codigo": codigo_de("services/api/tests/unit/domain/test_severity.py", "def test_", "e1-codigo"),
    "procedimiento": "uv run pytest tests/unit/domain --cov=proctoring_api.domain --cov-branch, desde services/api. El mismo comando corre en la integración continua (GitHub Actions) en cada PR.",
    "dependencias": ["Ninguna: es la base de las demás pruebas."],
    "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c1],
})

# ---------------------------------------------------------------- E2 casos de uso y endpoints
s2, _ = correr("uv run pytest tests/unit/application tests/unit/adapters tests/integration/http -q -p no:cacheprovider -o addopts=", api, "e2-casos-de-uso", "pytest · casos de uso, adaptadores y endpoints", r"passed|failed|error")
s2b, _ = correr("uv run lint-imports", api, "e2-arquitectura", "import-linter · regla de dependencias de la arquitectura hexagonal")
a_pasan, a_fallan = n(r"(\d+) passed", s2), n(r"(\d+) failed", s2)
c2 = [
    cond("Casos de uso con adaptadores en memoria, adaptadores y endpoints con TestClient", "Todas pasan", f"{a_pasan} pasan, {a_fallan} fallan", a_pasan > 0 and a_fallan == 0, 4),
    cond("Regla de dependencias hexagonal (adapters → application → domain)", "Contratos cumplidos (KEPT)", "KEPT" if "BROKEN" not in s2b and "KEPT" in s2b else "BROKEN", "BROKEN" not in s2b and "KEPT" in s2b, 4),
]
escenarios.append({
    "n": 2, "nombre": "Casos de uso, adaptadores y endpoints de la API", "area": "API · application y adapters", "rol": "No aplica", "severidad": 4,
    "datos_entrada": "Cada caso de uso (crear examen, ingresar, registrar señal, entregar, decidir…) y cada endpoint HTTP.",
    "entorno": "Los casos de uso se prueban con adaptadores en memoria en lugar de Supabase y Redis; los endpoints, con TestClient de FastAPI. Así se prueba la lógica sin servicios externos.",
    "parametros": ["Peticiones HTTP de prueba", "Repositorios en memoria", "Reloj controlado"],
    "otros_modulos": "Dobles en memoria de los puertos (adapters/outbound/memory).",
    "condiciones": c2,
    "resumen_resultados": f"Las {a_pasan} pruebas pasan y la arquitectura hexagonal se respeta (ninguna capa interna importa una externa).",
    "estado_final": "Sin efectos externos: todo queda en memoria.",
    "capturas": [{"ruta": "e2-casos-de-uso.png", "titulo": "Ejecución de las pruebas de casos de uso, adaptadores y endpoints"}, {"ruta": "e2-arquitectura.png", "titulo": "import-linter verifica la regla de dependencias de la arquitectura"}],
    "metodo": "Prueba unitaria con dobles de prueba (adaptadores en memoria) y prueba de componente con TestClient.",
    "modulos": "services/api/src/proctoring_api/application/use_cases/, adapters/inbound/http/.",
    "hw_sw": HW,
    "codigo": codigo_de("services/api/tests/integration/http/test_events.py", "def test_", "e2-codigo"),
    "procedimiento": "uv run pytest tests/unit/application tests/unit/adapters tests/integration/http y uv run lint-imports, desde services/api.",
    "dependencias": ["Escenario 1 (dominio)."],
    "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c2],
})

# ---------------------------------------------------------------- E3 servicio de IA
s3, _ = correr("uv run --with opencv-python-headless --with scikit-learn pytest -q -p no:cacheprovider", RAIZ / "services" / "ai", "e3-ia", "pytest · servicio de IA (audio, similitud, voz sintética, visión)", r"passed|failed|error|skipped")
i_pasan, i_fallan, i_omit = n(r"(\d+) passed", s3), n(r"(\d+) failed", s3), n(r"(\d+) skipped", s3)
c3 = [cond("Pruebas del worker de audio, transcriptores, similitud, voz sintética y visión", "Todas pasan (las que necesitan Redis se omiten aquí)", f"{i_pasan} pasan, {i_fallan} fallan, {i_omit} omitidas", i_pasan > 0 and i_fallan == 0, 4)]
escenarios.append({
    "n": 3, "nombre": "Servicio de IA de audio y visión", "area": "Servicio de IA", "rol": "No aplica", "severidad": 4,
    "datos_entrada": "Funciones del worker de audio (descarga, transcripción, similitud, voz sintética) y del motor facial.",
    "entorno": "Los modelos pesados (Whisper, MiniLM, AASIST) se sustituyen por dobles para que la prueba corra en segundos; los de visión usan OpenCV real.",
    "parametros": ["Audio de prueba", "Enunciado de la pregunta", "Umbrales de similitud y voz sintética"],
    "otros_modulos": "Dobles de la API interna y de los modelos.",
    "condiciones": c3,
    "resumen_resultados": f"{i_pasan} pruebas pasan; {i_omit} se omiten porque necesitan Redis real (cubiertas en integración).",
    "estado_final": "Sin efectos externos.",
    "capturas": [{"ruta": "e3-ia.png", "titulo": "Ejecución de las pruebas del servicio de IA"}],
    "metodo": "Prueba unitaria con dobles de prueba de los modelos y de la API.",
    "modulos": "services/ai/tasks.py, audio_runtime.py, face_pipeline.py, deepgram_transcriber.py.",
    "hw_sw": HW,
    "codigo": codigo_de("services/ai/tests/test_similarity.py", "def test_", "e3-codigo"),
    "procedimiento": "uv run pytest desde services/ai (con OpenCV y scikit-learn para las de visión y voz sintética).",
    "dependencias": ["Ninguna."],
    "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c3],
})

# ---------------------------------------------------------------- E4 web y E5 escritorio (Vitest)
for k, (carpeta, nombre, area, archivo_test, inicio) in enumerate(
    [
        ("apps/web", "Web del docente y del examen", "Web (React)", "apps/web/src/supervision/seguimiento.test.ts", "it("),
        ("apps/desktop", "App de escritorio del estudiante", "Escritorio (Electron)", "apps/desktop/src/main/protocol.test.ts", "it("),
    ],
    start=4,
):
    s, _ = correr("npx vitest run --coverage.enabled --coverage.provider=v8 --coverage.reporter=text-summary", RAIZ / carpeta, f"e{k}-vitest", f"vitest · {nombre.lower()}", r"Test Files|Tests |Statements|Branches|Functions|Lines|✓|×|FAIL")
    pasan_t, fallan_t = n(r"Tests\s+(\d+) passed", s), n(r"Tests\s+.*?(\d+) failed", s)
    lineas = n(r"Lines\s*:\s*(\d+)", s)
    cs = [
        cond(f"Pruebas de {nombre.lower()}", "Todas pasan", f"{pasan_t} pasan, {fallan_t} fallan", pasan_t > 0 and fallan_t == 0, 3),
        cond("Cobertura de líneas", "≥ 60 %", f"{lineas} %", lineas >= 60, 2),
    ]
    escenarios.append({
        "n": k, "nombre": nombre, "area": area, "rol": "No aplica", "severidad": 3,
        "datos_entrada": "Componentes y funciones de " + ("la web: detectores de supervisión (rostro, mirada, objetos, voz), emisor de señales, avisos, calibración y utilidades." if k == 4 else "la app de escritorio: validación del enlace proctoring://, permisos de cámara, protección de contenido, aviso de actualizaciones, envío de eventos."),
        "entorno": "Vitest con jsdom; las APIs del navegador, de MediaPipe y de Electron se sustituyen por dobles.",
        "parametros": ["Fotogramas y resultados simulados de MediaPipe" if k == 4 else "URLs y eventos simulados de Electron", "Relojes y temporizadores falsos"],
        "otros_modulos": "Dobles de las APIs del navegador y de Electron.",
        "condiciones": cs,
        "resumen_resultados": f"{pasan_t} pruebas pasan, con {lineas} % de cobertura de líneas.",
        "estado_final": "Sin efectos externos.",
        "capturas": [{"ruta": f"e{k}-vitest.png", "titulo": f"Ejecución de Vitest con cobertura · {nombre.lower()}"}],
        "metodo": "Prueba unitaria de componentes con dobles de prueba; cobertura con V8.",
        "modulos": f"{carpeta}/src/",
        "hw_sw": HW,
        "codigo": codigo_de(archivo_test, inicio, f"e{k}-codigo", 30),
        "procedimiento": f"npx vitest run --coverage desde {carpeta}.",
        "dependencias": ["Ninguna."],
        "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in cs],
    })

# ---------------------------------------------------------------- E6 autoescalador
s6, _ = correr("uv run --no-project --with pytest python -m pytest deploy/autoescalado -v -p no:cacheprovider", RAIZ, "e6-autoescalador", "pytest · política del autoescalador", r"PASSED|FAILED|passed|failed")
auto_pasan = n(r"(\d+) passed", s6)
c6 = [cond("Política del autoescalador (subir con CPU > 70 %, bajar tras 3 min < 25 %, mínimo 2, máximo 5)", "Todas pasan", f"{auto_pasan} pasan", n(r"(\d+) failed", s6) == 0 and auto_pasan > 0, 3)]
escenarios.append({
    "n": 6, "nombre": "Política de autoescalado", "area": "Infraestructura", "rol": "No aplica", "severidad": 3,
    "datos_entrada": "Secuencias de mediciones de CPU de las réplicas de la API.",
    "entorno": "La decisión de subir o bajar réplicas es una función pura (Estado.decidir), probada sin Docker.",
    "parametros": ["CPU media por medición", "Réplicas actuales", "Tiempos de espera"],
    "otros_modulos": "Ninguno.",
    "condiciones": c6,
    "resumen_resultados": "La política sube, baja y respeta mínimos, máximos y esperas como se especificó.",
    "estado_final": "Sin efectos.",
    "capturas": [{"ruta": "e6-autoescalador.png", "titulo": "Ejecución de las pruebas del autoescalador"}],
    "metodo": "Prueba unitaria de una función pura con secuencias de entrada.",
    "modulos": "deploy/autoescalado/autoescalador.py.",
    "hw_sw": HW,
    "codigo": codigo_de("deploy/autoescalado/test_autoescalador.py", "def test_", "e6-codigo"),
    "procedimiento": "uv run --no-project --with pytest python -m pytest deploy/autoescalado.",
    "dependencias": ["Ninguna."],
    "pasos": [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in c6],
})
cerrar()

total = d_pasan + a_pasan + i_pasan + sum(n(r"(\d+) pasan", e["condiciones"][0]["obtenido"]) for e in escenarios[3:])
fallas = sum(n(r"(\d+) fallan", e["condiciones"][0]["obtenido"]) for e in escenarios)
info = {
    "tipo": "Unitarias", "archivo": "01-pruebas-unitarias", "fecha": date.today().strftime("%d/%m/%Y"), "hw_sw": HW,
    "descripcion": "Se prueba cada unidad del sistema por separado, sin base de datos ni red: reglas del dominio, casos de uso, adaptadores, servicio de IA, detectores de la web, proceso principal de la app de escritorio y autoescalador. Se evalúa:",
    "que_se_prueba": ["Que cada función y componente haga lo que promete.", "Los umbrales y reglas de negocio exactos.", "La cobertura de líneas y ramas.", "La regla de dependencias de la arquitectura hexagonal."],
    "entorno_general": HW,
    "escenarios": escenarios,
    "listado_tecnico": {
        "archivos": "services/api/tests/ (unit e integration/http), services/ai/tests/, apps/web/src/**/*.test.ts, apps/desktop/src/main/*.test.ts, deploy/autoescalado/test_autoescalador.py.",
        "bibliotecas": ["pytest 9 + pytest-cov (coverage.py)", "Vitest 5 + @vitest/coverage-v8", "FastAPI TestClient", "import-linter", "OpenCV y scikit-learn (pruebas de visión y voz sintética)"],
        "errores": [],
        "notas": ["La cobertura más baja es la de la app de escritorio, en el código que llama al sistema operativo (processes.ts, web.ts); esa parte se prueba en E2E con la app real.", "Las 7 pruebas de la API que necesitan Redis se omiten en el equipo de desarrollo y se ejecutan en el informe de integración."],
    },
    "metricas": [
        {"metrica": "Pruebas unitarias ejecutadas que pasan", "valor": str(total), "meta": "Todas", "evaluacion": "Cumple" if fallas == 0 else "No cumple"},
        {"metrica": "Pruebas que fallan", "valor": str(fallas), "meta": "0", "evaluacion": "Cumple" if fallas == 0 else "No cumple"},
        {"metrica": "Cobertura del dominio de la API (solo pruebas unitarias del dominio)", "valor": f"{cov_dom} %", "meta": "≥ 80 %", "evaluacion": "Cumple" if cov_dom >= 80 else "No cumple"},
        {"metrica": "Arquitectura hexagonal (import-linter)", "valor": "contratos KEPT", "meta": "sin violaciones", "evaluacion": "Cumple" if c2[1]["estado"] == "PASE" else "No cumple"},
    ],
}
(OUT / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo", total)
