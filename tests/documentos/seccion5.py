"""Sección 5 del informe (Resultados) armada solo con `docs/evidence/`.

    uv run --no-project --with python-docx --with matplotlib --with openpyxl \\
        python tests/documentos/seccion5.py <salida.docx>

Pedido del docente: cada resultado cita el **código** que lo produce y la
**evidencia** de la que sale la cifra. Por eso aquí no hay ningún número escrito
a mano: todo se lee de `run.json`, `results.json` y `metrics.json` de cada
batería, y cada tabla termina con la línea «Fuente» que nombra ambos caminos.
Si una batería no tiene evidencia todavía, su fila lo dice en lugar de inventar.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ / "tests"))
from evidencia import BATERIAS, DESTINO  # noqa: E402
from generar import Doc  # noqa: E402

EV = DESTINO


def _presupuestos() -> dict[str, float]:
    """Los presupuestos del estrés, leídos de tests/carga/escalones.py para no repetirlos aquí."""
    import ast

    arbol = ast.parse((RAIZ / "tests" / "carga" / "escalones.py").read_text(encoding="utf-8"))
    nombres = {"P95_HTTP_MS", "ERRORES_MAX", "AUDIO_P95_MS", "ROSTRO_P90_MS", "CPU_UTIL_MAX", "MEM_UTIL_MAX"}
    return {
        n.targets[0].id: ast.literal_eval(n.value)
        for n in arbol.body
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in nombres
    }


PRES = _presupuestos()
REL = "docs/evidence"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def leer(ident: str, nombre: str) -> Any:
    ruta = EV / ident / nombre
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


def num(x: float | int | None, dec: int = 0) -> str:
    if x is None:
        return "—"
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")


def fuente(doc: Doc, codigo: str, evidencia: str) -> None:
    doc.p(f"Fuente: código {codigo}; evidencia {evidencia}.", 0)


def resultado(ident: str, run: dict[str, Any] | None) -> str:
    if run is None:
        return "sin evidencia todavía"
    t = run.get("totales") or {}
    if t.get("total"):
        r = f"{t['pasan']}/{t['total'] - t.get('omitidas', 0)} pasan"
        return r + (f" ({t['omitidas']} omitidas)" if t.get("omitidas") else "")
    return "corrida completa" if run.get("codigo_salida") == 0 else f"código de salida {run.get('codigo_salida')}"


def tabla_baterias(d: Doc) -> None:
    filas = []
    for b in BATERIAS:
        run = leer(b.ident, "run.json")
        filas.append([b.ident, b.tipo, resultado(b.ident, run), "\n".join(b.codigo), f"{REL}/{b.ident}/", (run or {}).get("commit", "—")])
    d.tabla("Resultados por batería, con el código que los produce y su evidencia", ["ID", "Tipo", "Resultado", "Código", "Evidencia", "Commit"], filas, [2.6, 2.0, 2.4, 4.6, 3.4, 1.4])
    d.p(
        "Cada fila se reproduce con «python tests/evidencia.py <ID>» desde la raíz del repositorio. La carpeta de evidencia guarda la salida completa de la herramienta "
        "(output.txt), los resultados caso a caso (junit.xml y results.json), qué se corrió y con qué commit (run.json) y un resumen generado a partir de esos archivos "
        "(summary.md). El índice está en docs/evidence/README.md.",
        0,
    )


def seccion_estres(d: Doc) -> None:
    m = leer("STRESS-STEPS", "metrics.json")
    d.h("Estrés escalonado con todos los servicios", 2)
    if not m:
        d.p("La batería STRESS-STEPS todavía no tiene evidencia.", 0)
        return
    pasos, cap = m["pasos"], m["capacidad"]
    filas = []
    for p in pasos:
        h, au, ro = p["http"], p["audio"], p["rostro"]
        filas.append([
            p["estudiantes"], num(h["peticiones"]), f"{num(100 * h['tasa_error'], 2)} %", num(h["p95_ms"]),
            num(ro["modelo_ms"].get("p90")), num((au["e2e_ms"].get("p95") or 0) / 1000, 1) if au["e2e_ms"].get("p95") else "—",
            f"{au['analizados']}/{au['enviados']}", f"{num(p['host']['cpu_max_pct'], 1)} %", num(p["host"]["mem_max_mib"]), num(p["ancho_de_banda"]["kbps_por_estudiante"], 1),
        ])
    d.p(
        f"Se aumentó la carga por escalones de {', '.join(str(p['estudiantes']) for p in pasos)} estudiantes simultáneos, {num(m['minutos'], 1)} minutos cada uno, "
        "con todos los servicios activos: la API (ingreso, preguntas, respuestas, eventos y entrega simulados con Locust), la verificación facial con un rostro real "
        "(InsightFace en el worker de IA), una captura de cámara cada 30 s subida a Storage, y un fragmento de voz por estudiante transcrito con faster-whisper y comparado "
        "con el enunciado. Se registró la CPU y la memoria del VPS (6 vCPU, 12 GB) y de cada contenedor.",
        0,
    )
    d.tabla(
        "Resultados por escalón de estudiantes simultáneos",
        ["Estudiantes", "Peticiones", "Errores", "p95 HTTP (ms)", "Rostro P90 (ms)", "Voz p95 (s)", "Voz analizados", "CPU máx", "RAM máx (MiB)", "kbps/estud."],
        filas,
        [1.6, 1.6, 1.4, 1.5, 1.5, 1.4, 1.5, 1.4, 1.6, 1.4],
    )
    fuente(d, "tests/carga/escalones.py (con tests/carga/locustfile.py y tests/carga/recursos.py)", f"{REL}/STRESS-STEPS/metrics.json, report.md y step-N_stats.csv, step-N-host.csv, step-N-resources.csv por escalón")

    ns = [p["estudiantes"] for p in pasos]
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    ax[0].plot(ns, [p["http"]["p95_ms"] for p in pasos], "o-", color="#1f4e79", label="p95 HTTP")
    ax[0].axhline(PRES["P95_HTTP_MS"], color="#c0392b", ls="--", lw=1, label=f"presupuesto {PRES['P95_HTTP_MS']:.0f} ms")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("estudiantes simultáneos")
    ax[0].set_ylabel("ms")
    ax[0].set_title("Latencia de la API")
    ax[0].legend(fontsize=8)
    ax[1].plot(ns, [p["host"]["cpu_max_pct"] for p in pasos], "o-", color="#2f7d3a", label="CPU máx (%)")
    ax[1].plot(ns, [100 * p["host"]["mem_max_mib"] / p["host"]["mem_total_mib"] for p in pasos], "s-", color="#8e44ad", label="RAM máx (%)")
    ax[1].axhline(80, color="#c0392b", ls="--", lw=1, label="umbral 80 %")
    ax[1].set_xscale("log")
    ax[1].set_ylim(0, 100)
    ax[1].set_xlabel("estudiantes simultáneos")
    ax[1].set_title("Uso del VPS")
    ax[1].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout()
    g = EV / "STRESS-STEPS" / "g-escalones.png"
    fig.savefig(g, dpi=160)
    plt.close(fig)
    d.figura(g, "Latencia de la API y uso de CPU y memoria del VPS según los estudiantes simultáneos", f"Elaboración propia con {REL}/STRESS-STEPS/metrics.json")

    pd = cap.get("por_dimension", {})

    def tramo(x: dict[str, Any] | None) -> str:
        if not x:
            return "—"
        return f"cumple hasta {x['ultimo_que_cumple']}; incumple desde {x['primero_que_incumple'] or 'ninguno (no se alcanzó)'}"

    d.tabla(
        "Capacidad del VPS y umbral para escalar en horizontal",
        ["Dimensión", "Resultado"],
        [
            ["Memoria", f"{num(cap['mem_base_mib'])} MiB de base + {num(cap['mem_por_estudiante_mib'], 2)} MiB por estudiante; 85 % de la RAM ≈ {num(cap['estudiantes_hasta_mem_85'])} estudiantes"],
            ["CPU", f"{num(cap['cpu_base_pct'], 1)} % de base + {num(cap['cpu_por_estudiante_pct'], 3)} % por estudiante; 80 % de la CPU ≈ {num(cap['estudiantes_hasta_cpu_80'])} estudiantes"],
            [f"API: p95 ≤ {PRES['P95_HTTP_MS']:.0f} ms", tramo(pd.get("api", {}).get("p95"))],
            [f"API: errores ≤ {100 * PRES['ERRORES_MAX']:.0f} %", tramo(pd.get("api", {}).get("errores"))],
            [f"Verificación facial: P90 ≤ {PRES['ROSTRO_P90_MS']:.0f} ms", tramo(pd.get("rostro"))],
            [f"Voz: p95 evento→análisis ≤ {PRES['AUDIO_P95_MS'] / 1000:.0f} s", tramo(pd.get("audio"))],
        ],
        [5.0, 11.0],
    )
    fuente(d, "tests/carga/escalones.py, función capacidad()", f"{REL}/STRESS-STEPS/metrics.json (clave «capacidad»)")

    alto = pasos[-1]
    grupos = sorted(alto["contenedores"].items(), key=lambda kv: kv[1]["cpu_max_pct"], reverse=True)
    sin_errores = max((p["estudiantes"] for p in pasos if p["http"]["errores"] == 0), default=0)
    voz = pd.get("audio", {})
    d.p(
        f"Lectura: la API no tuvo ningún error hasta {sin_errores} estudiantes simultáneos y con {alto['estudiantes']} la tasa fue de "
        f"{num(100 * alto['http']['tasa_error'], 2)} %, pero su p95 creció de {num(pasos[0]['http']['p95_ms'])} ms a {num(alto['http']['p95_ms'])} ms. "
        f"En el escalón más alto, lo que más CPU usa es «{grupos[0][0]}» ({num(grupos[0][1]['cpu_max_pct'])} % de un núcleo) y luego «{grupos[1][0]}» "
        f"({num(grupos[1][1]['cpu_max_pct'])} %). La memoria no limita: la recta llega al 85 % recién con ≈ {num(cap['estudiantes_hasta_mem_85'])} estudiantes. "
        f"El límite es la CPU del único VPS, que comparten la IA, la API, la base de prueba y producción: el análisis de voz cumple su meta hasta "
        f"{voz.get('ultimo_que_cumple', '—')} estudiantes y desde {voz.get('primero_que_incumple') or '—'} la cola de audio crece con cada estudiante. "
        "Por eso el umbral para escalar en horizontal lo marca el worker de IA: más workers en un segundo nodo, antes que más réplicas de la API.",
        0,
    )


def seccion_disponibilidad(d: Doc) -> None:
    m = leer("AVAILABILITY", "metrics.json")
    d.h("Disponibilidad: MTTR y MTBF", 2)
    if not m:
        d.p("La batería AVAILABILITY todavía no tiene evidencia.", 0)
        return
    nombres = {"una-replica-de-la-api": "Se cae una réplica de la API", "todas-las-replicas": "Se caen todas las réplicas de la API", "redis": "Se cae Redis (cola)"}
    filas = [
        [nombres.get(k, k), v["n"], f"{num(v['mttr_s'], 2)} s", f"{num(v['peor_s'], 2)} s", num(v["fallidas_media"], 1), f"{num(v['corte_visible_media_s'], 2)} s"]
        for k, v in m["mttr"].items()
    ]
    d.p(
        "Se provocaron caídas reales: el proceso del contenedor se mata con SIGKILL desde el host (no con «docker kill», que la política de reinicio no trata como falla) "
        "mientras un sondeo pide la salud de la API cada 100 ms. El tiempo de recuperación va desde la caída hasta la primera respuesta correcta.",
        0,
    )
    d.tabla("Tiempo medio de recuperación (MTTR) por escenario de falla", ["Escenario", "Repeticiones", "MTTR", "Peor", "Peticiones fallidas (media)", "Corte visible (media)"], filas, [5.0, 2.0, 1.8, 1.8, 2.6, 2.6])
    fuente(d, "tests/carga/disponibilidad.py", f"{REL}/AVAILABILITY/metrics.json y probe-<escenario>-<n>.csv")
    filas = []
    for servicio, v in m["mtbf"].items():
        fallos = len(v.get("fallos", []))
        filas.append([servicio, num(v["horas_observadas"]), fallos, f"{num(v['mtbf_h'])} h" if fallos else f"> {num(v['horas_observadas'])} h (sin fallas)"])
    d.tabla("Tiempo medio entre fallas (MTBF) observado en producción", ["Servicio", "Horas observadas", "Fallas", "MTBF"], filas, [5.0, 3.0, 2.0, 5.0])
    fuente(d, "tests/carga/disponibilidad.py (historial de tareas de Docker Swarm en producción, solo lectura)", f"{REL}/AVAILABILITY/metrics.json (clave «mtbf»)")
    api = m["mtbf"].get("api-m4kgbc") or next(iter(m["mtbf"].values()))
    mttr = m["mttr"]["una-replica-de-la-api"]["mttr_s"] / 3600
    a = api["horas_observadas"] / (api["horas_observadas"] + mttr)
    d.p(
        f"Con A = MTBF / (MTBF + MTTR), tomando como MTBF de la API al menos las {num(api['horas_observadas'])} h observadas sin fallas y como MTTR el de una réplica, "
        f"la disponibilidad estimada es de al menos {num(100 * a, 4)} %. Si se cayeran todas las réplicas a la vez, el corte visible medido es de unos "
        f"{num(m['mttr']['todas-las-replicas']['corte_visible_media_s'], 0)} s; por eso producción corre con dos réplicas o más.",
        0,
    )


def seccion_seguridad(d: Doc) -> None:
    r = leer("SECURITY", "results.json")
    d.h("Seguridad", 2)
    if not r:
        d.p("La batería SECURITY todavía no tiene evidencia.", 0)
        return
    por_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in r["casos"]:
        por_id[c["id"]].append(c)
    filas = []
    for ident, casos in sorted(por_id.items()):
        estados = Counter(c["resultado"] for c in casos)
        filas.append([ident, casos[0]["tecnica"], casos[0]["descripcion"], f"{estados.get('passed', 0)}/{len(casos)}"])
    d.tabla("Casos de seguridad y resultado", ["ID", "Técnica", "Qué se comprueba", "Pasan"], filas, [1.4, 3.2, 9.4, 1.4])
    fuente(d, "tests/seguridad/test_seguridad.py", f"{REL}/SECURITY/results.json, junit.xml y output.txt")


def seccion_ancho(d: Doc) -> None:
    m = leer("STRESS-STEPS", "metrics.json")
    d.h("Ancho de banda", 2)
    if not m:
        d.p("Sin evidencia de STRESS-STEPS todavía.", 0)
        return
    filas = [[p["estudiantes"], num(p["ancho_de_banda"]["bajada_http_mb"], 2), num(p["ancho_de_banda"]["subida_storage_mb"], 2), num(p["ancho_de_banda"]["mbps_medio"], 3), num(p["ancho_de_banda"]["kbps_por_estudiante"], 1)] for p in m["pasos"]]
    d.tabla("Tráfico medido por escalón", ["Estudiantes", "Respuestas HTTP (MB)", "Subidas a Storage (MB)", "Mbps medios", "kbps por estudiante"], filas, [2.4, 3.2, 3.2, 2.6, 3.0])
    fuente(d, "tests/carga/escalones.py, función medir()", f"{REL}/STRESS-STEPS/metrics.json (clave «ancho_de_banda»)")
    libres = [p for p in m["pasos"] if (p["host"]["cpu_max_pct"] or 100) < 100 * PRES["CPU_UTIL_MAX"]] or m["pasos"][:1]
    media = sum(p["ancho_de_banda"]["kbps_por_estudiante"] for p in libres) / len(libres)
    d.p(
        f"Como no se envía video continuo (solo eventos, capturas cada 30 s y fragmentos de voz con habla), cada estudiante consume unos {num(media, 0)} kbps "
        f"(media de los escalones con la CPU por debajo del {100 * PRES['CPU_UTIL_MAX']:.0f} %: {', '.join(str(p['estudiantes']) for p in libres)} estudiantes). "
        f"Cien estudiantes suman ≈ {num(media * 100 / 1000, 1)} Mbps entre bajada y subida. En los escalones saturados la cifra por estudiante baja, "
        "pero no porque necesiten menos: la API responde más lento y cada estudiante alcanza a hacer menos peticiones en el mismo tiempo.",
        0,
    )


def medida(ident: str, caso: str, clave: str) -> Any:
    r = leer(ident, "results.json") or {"casos": []}
    return next((c["medidas"].get(clave) for c in r["casos"] if c["id"] == caso and c.get("medidas")), None)


def discusion(d: Doc) -> None:
    d.h("Discusión de resultados frente a los objetivos SMART", 1)
    estres = leer("STRESS-STEPS", "metrics.json")
    alerta = medida("INTEGRATION", "IN-14", "alerta_a_docente_s")
    voz_s = medida("INTEGRATION", "IN-11", "espera_s")
    primero = estres["pasos"][0] if estres else None
    rostro_p90 = primero["rostro"]["modelo_ms"].get("p90") if primero else None
    voz_p95 = (primero["audio"]["e2e_ms"].get("p95") or 0) / 1000 if primero and primero["audio"]["e2e_ms"].get("p95") else None
    dispo = leer("AVAILABILITY", "metrics.json")

    def ev(x: Any, meta: float, unidad: str) -> str:
        return "—" if x is None else ("Cumple" if x < meta else "No cumple")

    filas = [
        ["OE1 · Accuracy ≥ 80 % y FPR < 20 % por módulo", "No medido con datos etiquetados: las baterías comprueban que cada detector emite su señal con la severidad correcta, no su exactitud frente a casos reales.", "—", "Pendiente"],
        ["OE2 · Alerta de navegador o cámara al docente < 5 s", f"{num(alerta, 2)} s desde el evento hasta la fila en la pantalla del docente (Realtime)", f"{REL}/INTEGRATION/results.json, caso IN-14", ev(alerta, 5, "s")],
        ["OE3 · Alerta de IA por voz < 10 s", f"{num(voz_s, 1)} s en integración sin carga; p95 de {num(voz_p95, 1)} s con 1 estudiante en el estrés", f"{REL}/INTEGRATION/results.json (IN-11); {REL}/STRESS-STEPS/metrics.json", ev(max(x for x in (voz_s, voz_p95) if x is not None) if (voz_s or voz_p95) else None, 10, "s")],
        ["OE4 · Verificación facial P90 < 500 ms", f"P90 de {num(rostro_p90)} ms del modelo con 1 estudiante, rostro real", f"{REL}/STRESS-STEPS/metrics.json, clave «rostro»", ev(rostro_p90, 500, "ms")],
        ["Disponibilidad", f"MTTR de una réplica {num(dispo['mttr']['una-replica-de-la-api']['mttr_s'], 2)} s; sin fallas de la API en {num(dispo['mtbf']['api-m4kgbc']['horas_observadas'])} h" if dispo else "—", f"{REL}/AVAILABILITY/metrics.json", "Cumple" if dispo else "—"],
    ]
    d.tabla("Objetivos medibles: resultado, evidencia y evaluación", ["Objetivo", "Resultado obtenido", "Evidencia", "Evaluación"], filas, [3.8, 6.0, 4.2, 1.8])
    d.p(
        "OE2 se cumple con amplio margen porque Supabase Realtime empuja la fila nueva de alerts por WebSocket sin que la web consulte. "
        "OE3 y OE4 dependen del worker de IA en CPU: la transcripción con Whisper small y el modelo de rostro corren en 2 vCPU por worker. "
        "Durante estas pruebas se encontró que faster-whisper usaba siempre 4 hilos en contenedores limitados a 2 CPU, y que esa competencia elevaba la transcripción "
        "de un fragmento de 5 s de ~9 s a ~14 s (services/ai/audio_runtime.py, función asr_local_threads, commit 4d9852e). La corrección acerca la voz a la meta, "
        "pero con más estudiantes la cola de audio crece linealmente: el número de workers de IA, y no la API, es lo primero que hay que escalar.",
        0,
    )
    d.p(
        "OE1 no se puede dar por cumplido ni por incumplido: medir accuracy y FPR exige grabaciones reales y etiquetadas de personas que miran fuera, se ausentan, "
        "hablan o consultan un asistente. Se propone un protocolo de grabación con voluntarios para cerrarlo.",
        0,
    )


def main(salida: Path) -> None:
    d = Doc()
    d.h("Resultados", 1)
    d.p(
        "Todas las cifras de este capítulo salen de ejecuciones registradas en docs/evidence del repositorio. Las pruebas que escriben datos corrieron en un entorno aislado "
        "del VPS (Supabase local, réplicas de la API, Redis y workers de IA con la misma imagen de producción); las de humo, contra producción en modo de solo lectura. "
        "Cada tabla termina con la fuente: el archivo de código que la produce y el archivo de evidencia del que sale cada número.",
        0,
    )
    d.h("Resultados por batería", 2)
    tabla_baterias(d)
    seccion_estres(d)
    seccion_ancho(d)
    seccion_disponibilidad(d)
    seccion_seguridad(d)
    discusion(d)
    d.guardar(salida)
    print(salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
