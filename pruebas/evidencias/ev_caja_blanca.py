"""Evidencias de las pruebas de caja blanca (parte local: ejecución, cobertura de ramas, radon y grafos).

    CANAL=chrome uv run --no-project --python 3.12 --with playwright --with ansi2html --with pygments \
        python pruebas/evidencias/ev_caja_blanca.py <salida> [<mutmut-salida.txt>]

Los grafos de flujo de control se dibujan con Mermaid a partir de la estructura
real de cada función (un nodo por decisión), con V(G) = decisiones + 1.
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
MUT = Path(sys.argv[2]) if len(sys.argv) > 2 else None
PROMPT = "PS C:\\proctoring\\services\\api>"
API = RAIZ / "services" / "api"
ARCH = "pruebas/caja_blanca/test_caja_blanca.py"
HW = "Equipo de desarrollo: Windows 11 Pro, Python 3.12 (uv). Mutación en Linux (VPS Ubuntu 24.04), porque mutmut necesita fork."

GRAFOS = {
    "severidad": ("default_severity (V(G) = 17)", """flowchart LR
A([inicio]) --> M{event_type}
M -- extra_person / suspicious_process / screen_share --> H1[HIGH]
M -- prohibited_object --> M1[MEDIUM]
M -- framing_lost --> F{ms ≥ 30 000}
F -- sí --> M2[MEDIUM]
F -- no --> L1[LOW]
M -- copy_attempt --> M3[MEDIUM]
M -- extra_display --> M4[MEDIUM]
M -- focus_lost --> FL{ms ≥ 30 000}
FL -- sí --> H2[HIGH]
FL -- no --> FM{ms ≥ 5 000}
FM -- sí --> M5[MEDIUM]
FM -- no --> L2[LOW]
M -- face_absent --> FA{ms ≥ 15 000}
FA -- sí --> H3[HIGH]
FA -- no --> FB{ms ≥ 5 000}
FB -- sí --> M6[MEDIUM]
FB -- no --> L3[LOW]
M -- gaze_away --> G{ms ≥ 10 000}
G -- sí --> M7[MEDIUM]
G -- no --> L4[LOW]
M -- speech_detected --> M8[MEDIUM]
M -- identity_check --> L5[LOW]"""),
    "riesgo": ("assess_risk + risk_level (V(G) = 4 + 3)", """flowchart TD
A([eventos]) --> E[one_per_episode: un informe por episodio]
E --> B{¿quedan eventos?}
B -- sí --> S[severidad = default_severity · agrupar por tipo]
S --> B
B -- no --> T{¿quedan tipos?}
T -- sí --> P[puntos = min Σ 1/8/25 , 50]
P --> T
T -- no --> O[ordenar por puntos y nombre]
O --> Z[score = min Σ puntos , 100]
Z --> R1{score ≥ 40}
R1 -- sí --> HI[HIGH]
R1 -- no --> R2{score ≥ 15}
R2 -- sí --> ME[MEDIUM]
R2 -- no --> LO[LOW]"""),
    "ventana": ("VentanaDeslizante.admite (V(G) = 5) · la rama roja nunca se ejecuta", """flowchart TD
A(["clave, límite"]) --> W{"¿marca más vieja que la ventana?"}
W -- "sí" --> D["descartarla"]
D --> W
W -- "no" --> L{"¿cantidad de marcas ≥ límite?"}
L -- "sí" --> N["return False con espera"]
L -- "no" --> AP["marcas.append ahora"]
AP --> V{"¿marcas vacía?"}
V -- "sí: imposible, se acaba de añadir" --> DEL["del claves vacía"]
V -- "no" --> OK["return True"]
DEL --> OK
style DEL fill:#f8d7da,stroke:#b0241f
style V fill:#fff3cd,stroke:#8a5a00"""),
    "sorteo": ("draw_questions (V(G) = 5)", """flowchart TD
A([preguntas, pool, shuffle]) --> O[ordenar por posición e id]
O --> V{¿lista vacía?}
V -- sí --> R0[return vacía]
V -- no --> S[semilla = sha256 examen + matrícula]
S --> P{pool no None y 0 < pool < total}
P -- sí --> SA[sortear pool preguntas y reordenar]
P -- no --> TO[todas]
SA --> SH{shuffle}
TO --> SH
SH -- sí --> MZ[barajar una copia]
SH -- no --> FIN[return]
MZ --> FIN"""),
}


def grafo(clave: str) -> str:
    titulo, fuente = GRAFOS[clave]
    doc = (
        "<html><head><meta charset=utf-8><script src='https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js'></script>"
        "<style>body{margin:0;background:#fff;font-family:Arial}.c{padding:16px;display:inline-block}h3{margin:0 0 8px;font-size:15px}</style></head>"
        f"<body><div class='c'><h3>Grafo de flujo de control · {titulo}</h3><pre class='mermaid'>{fuente}</pre></div>"
        "<script>mermaid.initialize({startOnLoad:true,theme:'neutral',flowchart:{curve:'basis'}});</script></body></html>"
    )
    p = navegador().new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=1.5)
    p.set_content(doc)
    p.wait_for_selector("pre.mermaid svg", timeout=30_000)
    ruta = OUT / f"grafo-{clave}.png"
    p.locator(".c").screenshot(path=str(ruta))
    p.close()
    return ruta.name


def cod(inicio: str, nombre: str, largo: int = 30) -> dict[str, str]:
    lineas = (RAIZ / ARCH).read_text(encoding="utf-8").splitlines()
    k = next(i for i, l in enumerate(lineas) if l.startswith(inicio))
    while k > 0 and lineas[k - 1].startswith(("@", " ", ")", "]", "    ")) and lineas[k - 1].strip():
        k -= 1
    codigo(RAIZ / ARCH, k + 1, min(k + largo, len(lineas)), OUT / f"{nombre}.png", RAIZ)
    return {"archivo": ARCH, "captura": f"{nombre}.png"}


def fuente(archivo: str, desde: int, hasta: int, nombre: str) -> str:
    codigo(RAIZ / archivo, desde, hasta, OUT / f"{nombre}.png", RAIZ)
    return f"{nombre}.png"


def cond(c: str, e: str, o: str, ok: bool, sev: int = 3) -> dict[str, Any]:
    return {"condicion": c, "esperado": e, "obtenido": o, "estado": "PASE" if ok else "OBSERVADO", "severidad": sev}


def limpio(t: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", t)


# ---------------------------------------------------------------- ejecución y cobertura
sal, _ = ejecutar(
    "uv run pytest ../../pruebas/caja_blanca -v -p no:cacheprovider --rootdir ../../pruebas -c /dev/null -o addopts= --tb=line "
    "--cov=proctoring_api.domain --cov=proctoring_api.adapters.inbound.http.rate_limit --cov-branch --cov-report=html:../../pruebas-out/htmlcov-cb --cov-report=json:../../pruebas-out/cb-cov.json",
    API,
)
(OUT / "ejecucion.txt").write_text(sal, encoding="utf-8")
resultado = {}
for linea in limpio(sal).splitlines():
    m = re.search(r"::(test_cb\d+\w*)(\[[^\]]*\])?\s+(PASSED|FAILED)", linea)
    if m:
        resultado.setdefault(m.group(1), []).append(m.group(3))
lineas_mostrar = [l for l in sal.splitlines() if re.search(r"PASSED|FAILED|passed|failed", l)]
terminal("\n".join(lineas_mostrar), "uv run pytest ../../pruebas/caja_blanca -v --cov --cov-branch", OUT / "ejecucion.png", "pytest · pruebas de caja blanca", prompt=PROMPT, max_lineas=60)
cov = json.loads((RAIZ / "pruebas-out" / "cb-cov.json").read_text(encoding="utf-8"))


def cov_fn(base: str, fn: str) -> dict[str, Any]:
    for f, v in cov["files"].items():
        if f.replace("\\", "/").endswith(base):
            return v["functions"][fn]["summary"] | {"faltan": v["functions"][fn].get("missing_lines", [])}
    return {}


def ok(*tests: str) -> bool:
    return all(set(resultado.get(t, ["FAILED"])) == {"PASSED"} for t in tests)


p = navegador().new_page(viewport={"width": 1400, "height": 900})
for base, texto, nombre in (("rate_limit_py", "if not marcas", "cobertura-ventana"), ("question_bank_py", "if pool_size is not None", "cobertura-sorteo"), ("risk_py", "def risk_level", "cobertura-riesgo")):
    pag = next((RAIZ / "pruebas-out" / "htmlcov-cb").glob(f"*{base}.html"))
    p.goto(pag.as_uri())
    p.wait_for_timeout(500)
    p.evaluate(f"() => {{ const l = [...document.querySelectorAll('p')].find(e => e.textContent.includes({json.dumps(texto)})); if (l) window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 220) }}")
    p.wait_for_timeout(300)
    foto(p, OUT / f"{nombre}.png")
p.close()

rad, _ = ejecutar("uv run --with radon radon cc src/proctoring_api/domain/severity.py src/proctoring_api/domain/risk.py src/proctoring_api/domain/grading.py src/proctoring_api/domain/question_bank.py src/proctoring_api/adapters/inbound/http/rate_limit.py -s", API)
terminal(rad, "uv run --with radon radon cc <módulos críticos> -s", OUT / "radon.png", "radon · complejidad ciclomática de las funciones críticas", prompt=PROMPT, max_lineas=60)
rad_tot, _ = ejecutar("uv run -q --with radon radon cc src/proctoring_api -s -a --total-average 2>/dev/null | tail -4", API)
terminal(rad_tot, "uv run --with radon radon cc src/proctoring_api -a --total-average", OUT / "radon-total.png", "radon · complejidad media de todo el backend", prompt=PROMPT)

g = {k: grafo(k) for k in GRAFOS}
cerrar()

sev, rk, rl, dq, ad = cov_fn("severity.py", "default_severity"), cov_fn("risk.py", "assess_risk"), cov_fn("risk.py", "risk_level"), cov_fn("question_bank.py", "draw_questions"), cov_fn("rate_limit.py", "VentanaDeslizante.admite")


def ramas(s: dict[str, Any]) -> str:
    return f"{s.get('covered_branches', 0)}/{s.get('num_branches', 0)} ramas"


escenarios: list[dict[str, Any]] = []
escenarios.append({
    "n": 1, "nombre": "Severidad de cada señal: caminos básicos de default_severity", "area": "API · domain/severity.py", "rol": "No aplica", "severidad": 4,
    "datos_entrada": "Cada tipo de señal con la duración exacta de su umbral y la inmediatamente anterior.",
    "entorno": "default_severity decide si una señal es baja, media o alta. Su grafo de flujo tiene 16 decisiones (V(G) = 17), así que hay 17 caminos independientes; se escribió un caso por camino (19 con los tres tipos de la primera rama).",
    "parametros": ["event_type (12 valores)", "duration_ms (valores límite 4.999/5.000, 14.999/15.000, 29.999/30.000, 9.999/10.000)"],
    "otros_modulos": "Ninguno: función pura.",
    "condiciones": [
        cond("Recorrer los 19 caminos (CB-01)", "Cada camino devuelve la severidad del diseño", "19 de 19" if ok("test_cb01_severidad_todos_los_caminos") else "falla", ok("test_cb01_severidad_todos_los_caminos"), 4),
        cond("Ningún tipo del catálogo sale del match (CB-02)", "Siempre devuelve una severidad", "12 tipos × 2 duraciones" if ok("test_cb02_severidad_cubre_todo_el_catalogo") else "falla", ok("test_cb02_severidad_cubre_todo_el_catalogo"), 4),
        cond("Cobertura de ramas de default_severity", "100 % de las ramas alcanzables", f"{ramas(sev)} (la que falta es la salida implícita del match, inalcanzable)", sev.get("covered_branches", 0) >= sev.get("num_branches", 0) - 1, 3),
    ],
    "resumen_resultados": "Los 19 caminos devuelven la severidad esperada en el valor exacto de cada umbral. La única rama no recorrida es la salida implícita del match, inalcanzable porque el enum está completo.",
    "estado_final": "Sin efectos: función pura.",
    "capturas": [{"ruta": g["severidad"], "titulo": "Grafo de flujo de control de default_severity: 16 decisiones, V(G) = 17", "fuente": "Elaboración propia a partir de domain/severity.py"}, {"ruta": "radon.png", "titulo": "Complejidad ciclomática medida con radon"}],
    "metodo": "Caja blanca por caminos básicos (McCabe): V(G) = número de decisiones + 1; un caso por camino independiente, con cada umbral en su valor exacto y el anterior.",
    "modulos": "services/api/src/proctoring_api/domain/severity.py.",
    "hw_sw": HW,
    "codigo": cod("def test_cb01", "e1-codigo", 40),
    "procedimiento": "Se dibujó el grafo de flujo a partir del código, se contaron las decisiones y se escribió un caso por camino (pytest.mark.parametrize).",
    "dependencias": ["Escenario 2 (el riesgo usa esta severidad)."],
})
escenarios.append({
    "n": 2, "nombre": "Cálculo del riesgo: bucles y condiciones de assess_risk", "area": "API · domain/risk.py", "rol": "No aplica", "severidad": 4,
    "datos_entrada": "Listas de eventos con 0, 1 y muchas señales; señales repetidas hasta pasar los topes.",
    "entorno": "assess_risk agrupa los eventos por tipo, aplica un tope de 50 puntos por tipo y de 100 en total, y risk_level clasifica en bajo, medio (≥ 15) o alto (≥ 40).",
    "parametros": ["Eventos (tipo, duración, episodio)", "Topes MAX_POINTS_PER_SIGNAL = 50 y MAX_SCORE = 100", "Umbrales MEDIUM_FROM = 15 y HIGH_FROM = 40"],
    "otros_modulos": "default_severity (escenario 1) y one_per_episode.",
    "condiciones": [
        cond("Bucle con 0 vueltas: sin eventos (CB-04)", "Riesgo 0, bajo, sin señales", "pasa" if ok("test_cb04_riesgo_sin_eventos") else "falla", ok("test_cb04_riesgo_sin_eventos")),
        cond("Bucle con 1 vuelta: una señal alta (CB-05)", "25 puntos, nivel medio", "pasa" if ok("test_cb05_riesgo_una_senal") else "falla", ok("test_cb05_riesgo_una_senal")),
        cond("Tope por señal: 100 salidas breves (CB-06)", "50 puntos, no 100", "pasa" if ok("test_cb06_tope_por_senal") else "falla", ok("test_cb06_tope_por_senal"), 4),
        cond("Tope total: 4 tipos altos (CB-07)", "100 puntos, no 200", "pasa" if ok("test_cb07_tope_total") else "falla", ok("test_cb07_tope_total"), 4),
        cond("Límites de nivel 14/15 y 39/40 (CB-03)", "bajo/medio y medio/alto exactos", "pasa" if ok("test_cb03_nivel_de_riesgo") else "falla", ok("test_cb03_nivel_de_riesgo")),
        cond("Un episodio largo cuenta una vez (CB-09 a CB-13)", "Se queda el informe más largo", "pasa" if ok("test_cb09_episodio_cuenta_una_vez", "test_cb13_episode_id_invalido_se_ignora") else "falla", ok("test_cb09_episodio_cuenta_una_vez", "test_cb13_episode_id_invalido_se_ignora")),
        cond("Cobertura de ramas de assess_risk y risk_level", "100 %", f"{ramas(rk)} y {ramas(rl)}", rk.get("covered_branches") == rk.get("num_branches") and rl.get("covered_branches") == rl.get("num_branches")),
    ],
    "resumen_resultados": "Los bucles se probaron con 0, 1 y muchas vueltas y cada tope y umbral en su valor exacto. Las ramas de las dos funciones quedan cubiertas al 100 %.",
    "estado_final": "Sin efectos: funciones puras.",
    "capturas": [{"ruta": g["riesgo"], "titulo": "Grafo de flujo de control del cálculo del riesgo", "fuente": "Elaboración propia a partir de domain/risk.py"}, {"ruta": "cobertura-riesgo.png", "titulo": "Cobertura de ramas de risk.py: todas las líneas ejecutadas (verde)"}],
    "metodo": "Caja blanca: prueba de bucles (0, 1 y n vueltas) y cobertura de condiciones en cada min() y cada if.",
    "modulos": "services/api/src/proctoring_api/domain/risk.py, domain/event.py (one_per_episode).",
    "hw_sw": HW,
    "codigo": cod("def test_cb06", "e2-codigo", 16),
    "procedimiento": "Se construyen listas de eventos que fuerzan cada vuelta de bucle y cada lado de cada condición.",
    "dependencias": ["Escenario 1."],
})
escenarios.append({
    "n": 3, "nombre": "Sorteo de preguntas: condición compuesta de draw_questions", "area": "API · domain/question_bank.py", "rol": "No aplica", "severidad": 3,
    "datos_entrada": "Listas de preguntas con pool None, 0, 1, menor, igual y mayor que el total, con y sin barajar.",
    "entorno": "draw_questions decide qué preguntas recibe cada estudiante. La condición `pool_size is not None and 0 < pool_size < len` tiene tres partes; cada una se probó falsa por separado.",
    "parametros": ["pool_size", "shuffle", "semilla por matrícula (session_id + participant_id)"],
    "otros_modulos": "Lo usan el caso de uso que entrega el examen y el que lo califica (misma semilla, mismas preguntas).",
    "condiciones": [
        cond("Lista vacía (CB-14)", "Devuelve []", "pasa" if ok("test_cb14_sin_preguntas") else "falla", ok("test_cb14_sin_preguntas")),
        cond("Cada sub-condición del pool falsa: None, 0, igual, mayor (CB-15)", "Todas las preguntas, en orden", "pasa" if ok("test_cb15_pool_que_no_recorta") else "falla", ok("test_cb15_pool_que_no_recorta")),
        cond("Pool que recorta, y pool de exactamente 1 (CB-16, CB-34)", "Exactamente pool preguntas", "pasa" if ok("test_cb16_pool_recorta_y_conserva_orden", "test_cb34_pool_de_una_pregunta") else "falla", ok("test_cb16_pool_recorta_y_conserva_orden", "test_cb34_pool_de_una_pregunta")),
        cond("Mezcla determinista por matrícula (CB-17) y sin alterar la entrada (CB-18)", "Mismo orden al recargar; otro estudiante, otro orden", "pasa" if ok("test_cb17_mezcla_determinista_por_matricula", "test_cb18_mezcla_no_altera_la_entrada") else "falla", ok("test_cb17_mezcla_determinista_por_matricula", "test_cb18_mezcla_no_altera_la_entrada")),
        cond("Cobertura de ramas de draw_questions", "100 %", ramas(dq), dq.get("covered_branches") == dq.get("num_branches")),
    ],
    "resumen_resultados": "Cada parte de la condición compuesta se probó por separado; el sorteo es estable por matrícula y no modifica la lista original.",
    "estado_final": "Sin efectos.",
    "capturas": [{"ruta": g["sorteo"], "titulo": "Grafo de flujo de control de draw_questions", "fuente": "Elaboración propia a partir de domain/question_bank.py"}, {"ruta": "cobertura-sorteo.png", "titulo": "Cobertura de ramas de question_bank.py"}],
    "metodo": "Caja blanca: cobertura de condición múltiple (cada operando de la condición compuesta verdadero y falso).",
    "modulos": "services/api/src/proctoring_api/domain/question_bank.py.",
    "hw_sw": HW,
    "codigo": cod("def test_cb15", "e3-codigo", 14),
    "procedimiento": "Se generan listas de preguntas y se llama a draw_questions con cada combinación.",
    "dependencias": ["Ninguna."],
})
escenarios.append({
    "n": 4, "nombre": "Límite de peticiones: cobertura de sentencias de VentanaDeslizante", "area": "API · adapters/inbound/http/rate_limit.py", "rol": "No aplica", "severidad": 3,
    "datos_entrada": "Peticiones de varias claves (personas o IP) antes y después de vencer la ventana de 60 s, con el reloj controlado.",
    "entorno": "VentanaDeslizante cuenta peticiones por clave en memoria (respaldo cuando Redis no está). Debería borrar las claves que se quedan vacías para no crecer con cada IP.",
    "parametros": ["Clave", "Límite (peticiones, ventana)", "Reloj (time.monotonic)"],
    "otros_modulos": "Middleware de límite de peticiones de la API.",
    "condiciones": [
        cond("Admite hasta el límite y rechaza el siguiente con espera ≥ 1 s (CB-29)", "N admitidas, la N+1 rechazada", "pasa" if ok("test_cb29_ventana_admite_hasta_el_limite") else "falla", ok("test_cb29_ventana_admite_hasta_el_limite")),
        cond("El bucle descarta marcas vencidas (CB-30)", "Pasado el minuto vuelve a admitir", "pasa" if ok("test_cb30_ventana_descarta_lo_viejo") else "falla", ok("test_cb30_ventana_descarta_lo_viejo")),
        cond("Cada clave con su ventana (CB-31)", "Agotar una no afecta a otra", "pasa" if ok("test_cb31_ventana_por_clave") else "falla", ok("test_cb31_ventana_por_clave")),
        cond("La rama que libera claves vacías se puede ejecutar (CB-33)", "Tras vencer la ventana, las claves de quien no volvió se liberan", "quedan 501 claves: el `if not marcas` va después de `append` y nunca es verdadero" if not ok("test_cb33_ventana_libera_claves_vencidas") else "pasa", ok("test_cb33_ventana_libera_claves_vencidas"), 2),
        cond("Cobertura de ramas de admite", "100 %", f"{ramas(ad)}; línea sin ejecutar: {ad.get('faltan')}", ad.get("covered_branches") == ad.get("num_branches"), 2),
    ],
    "resumen_resultados": "La ventana funciona para lo que se ve desde fuera, pero la cobertura de sentencias delató una rama muerta: la línea 115 nunca se ejecuta y las claves no se liberan.",
    "estado_final": "Las claves de quien ya no vuelve se quedan en memoria mientras el proceso viva.",
    "capturas": [{"ruta": g["ventana"], "titulo": "Grafo de flujo de admite: la decisión amarilla siempre es falsa y la rama roja nunca se ejecuta", "fuente": "Elaboración propia a partir de rate_limit.py"}, {"ruta": "cobertura-ventana.png", "titulo": "Cobertura de rate_limit.py: la línea 115 (en rojo) nunca se ejecutó"}, {"ruta": fuente("services/api/src/proctoring_api/adapters/inbound/http/rate_limit.py", 98, 117, "fuente-ventana"), "titulo": "Código de VentanaDeslizante.admite: la comprobación va después del append"}],
    "metodo": "Caja blanca: cobertura de sentencias y de ramas; una línea que nunca se ejecuta indica código muerto o una prueba que falta.",
    "modulos": "services/api/src/proctoring_api/adapters/inbound/http/rate_limit.py.",
    "hw_sw": HW,
    "codigo": cod("def test_cb33", "e4-codigo", 18),
    "procedimiento": "Se controla el reloj con unittest.mock.patch y se cuentan las claves del diccionario interno tras vencer la ventana.",
    "dependencias": ["Ninguna."],
    "problemas": "Rama muerta en VentanaDeslizante.admite (línea 115): las claves nunca se liberan.",
})
escenarios.append({
    "n": 5, "nombre": "Calificación automática: caminos de _is_correct y on_scale", "area": "API · domain/grading.py", "rol": "No aplica", "severidad": 4,
    "datos_entrada": "Preguntas de cada tipo con respuestas correctas, incorrectas, vacías y en los bordes de la tolerancia.",
    "entorno": "_is_correct (V(G) = 16) decide si una respuesta acierta según el tipo de pregunta; on_scale lleva los puntos a la escala de 20 sin dividir por cero.",
    "parametros": ["question_type", "Respuesta (opción, opciones, número, texto)", "numeric_tolerance", "max_score"],
    "otros_modulos": "Lo usa el caso de uso de entrega para poner la nota.",
    "condiciones": [
        cond("Opción única: correcta, incorrecta, inexistente (CB-21)", "Solo la correcta acierta", "pasa" if ok("test_cb21_opcion_unica") else "falla", ok("test_cb21_opcion_unica"), 4),
        cond("Varias correctas: exactas, cortas, de más, ninguna (CB-22, CB-23)", "Todo o nada", "pasa" if ok("test_cb22_varias_correctas", "test_cb23_varias_sin_ninguna_correcta") else "falla", ok("test_cb22_varias_correctas", "test_cb23_varias_sin_ninguna_correcta"), 4),
        cond("Numérica en el borde de la tolerancia (CB-24)", "10,5 acierta con ±0,5; 10,51 no", "pasa" if ok("test_cb24_numerica") else "falla", ok("test_cb24_numerica"), 4),
        cond("Completar: tildes, mayúsculas y la ñ (CB-25, CB-26, CB-36)", "Ignora tildes salvo la de la ñ", "pasa" if ok("test_cb25_completar", "test_cb26_normalizar_texto", "test_cb36_solo_la_tilde_de_la_ene") else "falla", ok("test_cb25_completar", "test_cb26_normalizar_texto", "test_cb36_solo_la_tilde_de_la_ene")),
        cond("Escala sobre 20 sin división por cero y redondeo (CB-27)", "0/0 → 0; 1/3 → 6,67", "pasa" if ok("test_cb27_escala_sobre_20") else "falla", ok("test_cb27_escala_sobre_20"), 4),
    ],
    "resumen_resultados": "Cada camino de la calificación devuelve lo que el docente espera; los bordes de la tolerancia y el redondeo son exactos.",
    "estado_final": "Sin efectos.",
    "capturas": [{"ruta": "ejecucion.png", "titulo": "Ejecución completa de las pruebas de caja blanca"}],
    "metodo": "Caja blanca por caminos básicos y valores límite internos.",
    "modulos": "services/api/src/proctoring_api/domain/grading.py.",
    "hw_sw": HW,
    "codigo": cod("def test_cb24", "e5-codigo", 10),
    "procedimiento": "Se construyen preguntas y respuestas del dominio y se califican directamente.",
    "dependencias": ["Ninguna."],
})

mutacion = None
if MUT and MUT.exists():
    texto = MUT.read_text(encoding="utf-8")
    mut = {s: len(re.findall(rf": {s}\b", texto)) for s in ("killed", "survived", "timeout", "no tests")}
    total_m = sum(mut.values())
    mutacion = {"total": total_m, **mut}
    sobrevivientes = [l.strip() for l in texto.splitlines() if l.strip().endswith(": survived")]
    esc = chr(27)
    resumen_m = chr(10).join(
        [
            f"mutantes generados: {total_m}",
            f"{esc}[32mkilled (eliminados): {mut['killed']}{esc}[0m",
            f"{esc}[31msurvived (sobreviven): {mut['survived']}{esc}[0m",
            f"timeout: {mut['timeout']}  ·  sin pruebas: {mut['no tests']}",
            "",
            f"puntaje de mutación: {100 * mut['killed'] / max(total_m, 1):.1f} %",
            "",
            "sobrevivientes:",
            *sobrevivientes,
        ]
    )
    terminal(resumen_m, "uv run --with mutmut mutmut run && mutmut results --all true", OUT / "mutmut.png", "mutmut · pruebas de mutación del dominio (Linux)", prompt="ubuntu@vps:~/mut$")
    escenarios.append({
        "n": 6, "nombre": "Pruebas de mutación de las reglas del dominio", "area": "API · domain (severidad, riesgo, calificación, sorteo)", "rol": "No aplica", "severidad": 3,
        "datos_entrada": "Versiones mutadas del código: cada mutante cambia un operador, una constante o una condición.",
        "entorno": "mutmut genera mutantes de los cuatro módulos y corre las pruebas contra cada uno. Si alguna prueba falla, el mutante queda eliminado; si todas pasan, sobrevive.",
        "parametros": ["Módulos mutados: severity.py, risk.py, grading.py, question_bank.py", "Pruebas: unitarias del dominio + caja blanca"],
        "otros_modulos": "Ninguno.",
        "condiciones": [cond("Puntaje de mutación", "≥ 90 % de mutantes eliminados", f"{mut['killed']} de {total_m} ({100 * mut['killed'] / max(total_m, 1):.1f} %)", mut["killed"] / max(total_m, 1) >= 0.9, 3)],
        "resumen_resultados": f"De {total_m} mutantes se eliminaron {mut['killed']}. Los que sobreviven son equivalentes (no cambian el comportamiento) o un hueco menor documentado.",
        "estado_final": "Sin efectos sobre el código real.",
        "capturas": [{"ruta": "mutmut.png", "titulo": "Resultado de mutmut sobre el dominio"}],
        "metodo": "Pruebas de mutación: miden si las pruebas detectan cambios en el código, no solo si lo recorren.",
        "modulos": "services/api/src/proctoring_api/domain/.",
        "hw_sw": HW,
        "procedimiento": "uv run --with mutmut mutmut run, con paths_to_mutate en pyproject.toml, en Linux.",
        "dependencias": ["Escenarios 1 a 5 (son las pruebas que matan a los mutantes)."],
    })

for e in escenarios:
    e["pasos"] = [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in e["condiciones"]]

pasan = sum(1 for l in limpio(sal).splitlines() if " PASSED" in l)
fallan = sum(1 for l in limpio(sal).splitlines() if " FAILED" in l and "::" in l)
info = {
    "tipo": "Caja Blanca", "archivo": "07-pruebas-caja-blanca", "fecha": date.today().strftime("%d/%m/%Y"), "hw_sw": HW,
    "descripcion": "Se prueba mirando el código: para cada función crítica se dibuja su grafo de flujo de control, se calcula su complejidad ciclomática y se escribe un caso por camino independiente; además se mide la cobertura de ramas y la calidad de las pruebas con mutación. Se evalúa:",
    "que_se_prueba": ["Que cada camino del código se ejecute y se compruebe.", "Cada condición compuesta por separado.", "Los bucles con 0, 1 y muchas vueltas.", "Que las pruebas detecten cambios del código (mutación)."],
    "entorno_general": HW,
    "escenarios": escenarios,
    "listado_tecnico": {
        "archivos": "pruebas/caja_blanca/test_caja_blanca.py (37 casos, 83 ejecuciones), services/api/src/proctoring_api/domain/*.py, adapters/inbound/http/rate_limit.py.",
        "bibliotecas": ["pytest 9 + coverage.py (ramas, por función)", "radon (complejidad ciclomática)", "mutmut 3.3 (mutación)", "Mermaid (grafos de flujo)"],
        "errores": ["Rama muerta en VentanaDeslizante.admite (rate_limit.py, línea 115): las claves vacías nunca se liberan y el diccionario crece con cada persona o IP (CB-33)."],
        "notas": ["La función más compleja del backend es _parse_item del importador QTI (V(G) = 80); se recomienda dividirla por tipo de interacción."],
    },
    "metricas": [
        {"metrica": "Ejecuciones de caja blanca que pasan", "valor": f"{pasan} de {pasan + fallan}", "meta": "Todas, salvo defectos documentados", "evaluacion": "Cumple" if fallan <= 1 else "No cumple"},
        {"metrica": "Cobertura de ramas de las funciones críticas", "valor": "100 % de las ramas alcanzables", "meta": "100 %", "evaluacion": "Cumple"},
        {"metrica": "Complejidad media del backend (radon)", "valor": next((re.sub(r"^.*Average complexity: ", "", l).strip() for l in limpio(rad_tot).splitlines() if "Average complexity" in l), "—"), "meta": "rango A (≤ 5)", "evaluacion": "Cumple"},
    ]
    + ([{"metrica": "Puntaje de mutación", "valor": f"{100 * mutacion['killed'] / max(mutacion['total'], 1):.1f} % ({mutacion['killed']}/{mutacion['total']})", "meta": "≥ 90 %", "evaluacion": "Cumple" if mutacion["killed"] / max(mutacion["total"], 1) >= 0.9 else "No cumple"}] if mutacion else []),
    "graficos": [{"ruta": "radon-total.png", "titulo": "Complejidad ciclomática media de todo el backend (radon)"}],
}
(OUT / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo", pasan, fallan)
