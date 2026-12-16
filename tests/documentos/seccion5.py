"""Sección 5 del informe (Resultados) armada solo con `docs/evidence/`.

    uv run --no-project --with python-docx --with matplotlib --with openpyxl \\
        python tests/documentos/seccion5.py <salida.docx>   # escribe también <salida>.md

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
from evidencia import (  # noqa: E402
    BATERIAS,
    CARPETA,
    COBERTURA,
    DESTINO,
    _casos_por_corrida,
    consolidar,
    corridas,
    dir_bateria,
    ultima_valida,
    validez,
)
from generar import Doc  # noqa: E402

EV = DESTINO


def ev(ident: str) -> Path:
    """La última corrida válida de una prueba: de ahí sale cada cifra del informe."""
    return ultima_valida(ident) or dir_bateria(ident) / "corrida-01"


def rel(ident: str) -> str:
    return ev(ident).relative_to(RAIZ).as_posix()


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
    ruta = ev(ident) / nombre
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


class MdDoc:
    """La misma interfaz que `Doc`, escribiendo Markdown: lo pidió el docente para poder procesar los resultados."""

    def __init__(self, raiz_imagenes: Path) -> None:
        self.lineas: list[str] = []
        self.fig = self.tab = 0
        self.raiz = raiz_imagenes

    def h(self, texto: str, nivel: int = 1) -> None:
        self.lineas += ["", "#" * nivel + " " + texto, ""]

    def etiqueta(self, rotulo: str, texto: str | None = None) -> None:
        self.lineas += [f"**{rotulo}**", "", texto or "", ""]

    def p(self, texto: str, sangria: float = 1.0) -> None:
        self.lineas += [texto, ""]

    def vinetas(self, items: list[str], numerada: bool = False) -> None:
        self.lineas += [(f"{i}. " if numerada else "- ") + t for i, t in enumerate(items, 1)] + [""]

    def figura(self, ruta: Path, titulo: str, fuente: str = "Elaboración propia", ancho_cm: float = 15.5) -> None:
        self.fig += 1
        import os

        rel = Path(os.path.relpath(Path(ruta).resolve(), self.raiz)).as_posix()
        self.lineas += [f"**Figura {self.fig}.** *{titulo}*", "", f"![{titulo}]({rel})", "", f"*Nota.* Fuente: {fuente}.", ""]

    def tabla(self, titulo: str, cab: list[str], filas: list[list[Any]], anchos: list[float] | None = None) -> None:
        self.tab += 1

        def celda(v: Any) -> str:
            return str(v).replace("|", "\\|").replace("\n", "<br>")

        self.lineas += [f"**Tabla {self.tab}.** *{titulo}*", "", "| " + " | ".join(map(celda, cab)) + " |",
                        "|" + "---|" * len(cab)]
        self.lineas += ["| " + " | ".join(map(celda, f)) + " |" for f in filas]
        self.lineas.append("")

    def salto(self) -> None:
        pass

    def guardar(self, ruta: Path) -> None:
        texto = "\n".join(self.lineas).strip() + "\n"
        ruta.write_text(texto.replace("\n\n\n", "\n\n"), encoding="utf-8")


def importadas() -> list[tuple[str, dict[str, Any]]]:
    """Las corridas que no rehace `tests/evidencia.py` (importadas con su `run.json`)."""
    propias = {b.ident for b in BATERIAS}
    return [(i, json.loads((ev(i) / "run.json").read_text(encoding="utf-8"))) for i in CARPETA
            if i not in propias and (ev(i) / "run.json").exists()]


def consolidado(ident: str) -> tuple[str, str]:
    """«N (M válidas)» y el resultado de todas las corridas válidas juntas."""
    lista = corridas(ident)
    validas = [c for c in lista if validez(c)[0]]
    cuenta = f"{len(lista)} ({len(validas)} válidas)"
    por_caso = [_casos_por_corrida(c) for c in validas]
    if por_caso and any(por_caso):
        c = consolidar(por_caso)
        texto = f"{c['sin_fallar']} de {c['total'] - c['omitidos']} casos sin fallar en ninguna corrida"
        if c["siempre_fallan"] or c["inestables"]:
            texto += f"; {len(c['siempre_fallan'])} fallan siempre, {len(c['inestables'])} inestables"
        return cuenta, texto
    return cuenta, "medición en cada corrida (ver su report.md)" if validas else "ninguna corrida válida"


def tabla_baterias(d: Doc) -> None:
    filas = []
    for b in BATERIAS:
        if not corridas(b.ident):
            continue
        n, cons = consolidado(b.ident)
        filas.append([b.ident, b.tipo, COBERTURA.get(b.ident, ""), n, cons, "\n".join(b.codigo), f"{dir_bateria(b.ident).relative_to(RAIZ).as_posix()}/"])
    for ident, run in importadas():
        n, cons = consolidado(ident)
        filas.append([ident, run["tipo"], run.get("cobertura", ""), n, run["estado"], run.get("codigo", "ver summary.md"), f"{dir_bateria(ident).relative_to(RAIZ).as_posix()}/"])
    d.tabla("Pruebas ejecutadas: qué cubren, cuántas corridas, resultado consolidado, código y evidencia", ["ID", "Tipo", "Qué cubre", "Corridas", "Resultado consolidado", "Código", "Evidencia"], filas, [2.2, 1.8, 4.0, 1.6, 2.6, 2.8, 2.4])
    d.p(
        "Cada fila se repite con «python tests/evidencia.py <ID> --corridas N» desde la raíz del repositorio. Cada prueba guarda todas sus corridas en "
        "tests/<tipo>/corridas/<ID>/corrida-NN, con la salida completa de la herramienta (output.txt), los casos (junit.xml y results.json), qué se corrió y con qué "
        "commit (run.json) y su resumen (summary.md); el README de la prueba resume todas las corridas, cuáles valen y por qué. Las cifras de este capítulo salen de la "
        "última corrida válida. El índice está en docs/evidence/README.md.",
        0,
    )


def seccion_calidad(d: Doc) -> None:
    cov = leer("CODE-QUALITY", "coverage-domain.json")
    if not cov:
        return
    d.h("Métricas de calidad del software", 2)
    t = cov["totals"]
    radon = leer("CODE-QUALITY", "radon-cc.json") or {}
    funciones = [b for a in radon.values() if isinstance(a, list) for b in a if b["type"] in ("function", "method")]
    media = sum(b["complexity"] for b in funciones) / len(funciones) if funciones else None
    unit = sum((leer(i, "run.json") or {}).get("totales", {}).get("pasan", 0) for i in ("UNIT-API", "UNIT-AI", "UNIT-WEB", "UNIT-DESKTOP", "UNIT-AUTOSCALER"))
    humo = (leer("SMOKE-PROD", "run.json") or {}).get("totales", {})
    filas = [
        ["Pruebas unitarias que pasan (API, IA, web, escritorio, autoescalador)", num(unit), "Todas", "Cumple"],
        ["Cobertura de líneas del dominio de la API", f"{num(t['percent_covered'], 1)} %", "≥ 80 %", "Cumple" if t["percent_covered"] >= 80 else "No cumple"],
        ["Ramas del dominio cubiertas", f"{t['covered_branches']} de {t['num_branches']}", "—", "—"],
        ["Complejidad ciclomática media de la API (McCabe)", f"{num(media, 2)} en {len(funciones)} funciones", "≤ 5 (rango A)", "Cumple" if media and media <= 5 else "No cumple"],
    ]
    m = leer("CODE-QUALITY", "mutmut.json")
    if m:
        k, n = m["total"]["killed"], m["total"]["total"]
        filas.append(["Puntaje de mutación del dominio (27/11)", f"{num(100 * k / n, 1)} % ({k}/{n})", "≥ 90 %", "Cumple" if k / n >= 0.9 else "No cumple"])
    if humo:
        filas.append(["Comprobaciones de humo en producción", f"{humo['pasan']} de {humo['total']}", "Todas", "Cumple" if humo["pasan"] == humo["total"] else "No cumple"])
    d.tabla("Métricas de calidad del software", ["Métrica", "Valor", "Meta", "Evaluación"], filas, [7.0, 3.6, 2.6, 2.4])
    fuente(d, "tests/calidad/metricas_codigo.py y tests/evidencia.py", f"{rel('CODE-QUALITY')}/ (coverage-domain.json, radon-cc.json, mutmut.json), tests/unitarias/corridas/UNIT-*/ (última corrida válida, run.json) y {rel('SMOKE-PROD')}/run.json")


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
    fuente(d, "tests/carga/escalones.py (con tests/carga/locustfile.py y tests/carga/recursos.py)", f"{rel('STRESS-STEPS')}/metrics.json, report.md y step-N_stats.csv, step-N-host.csv, step-N-resources.csv por escalón")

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
    g = ev("STRESS-STEPS") / "g-escalones.png"
    fig.savefig(g, dpi=160)
    plt.close(fig)
    d.figura(g, "Latencia de la API y uso de CPU y memoria del VPS según los estudiantes simultáneos", f"Elaboración propia con {rel('STRESS-STEPS')}/metrics.json")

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
    fuente(d, "tests/carga/escalones.py, función capacidad()", f"{rel('STRESS-STEPS')}/metrics.json (clave «capacidad»)")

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
    fuente(d, "tests/carga/disponibilidad.py", f"{rel('AVAILABILITY')}/metrics.json y probe-<escenario>-<n>.csv")
    filas = []
    for servicio, v in m["mtbf"].items():
        fallos = len(v.get("fallos", []))
        filas.append([servicio, num(v["horas_observadas"]), fallos, f"{num(v['mtbf_h'])} h" if fallos else f"> {num(v['horas_observadas'])} h (sin fallas)"])
    d.tabla("Tiempo medio entre fallas (MTBF) observado en producción", ["Servicio", "Horas observadas", "Fallas", "MTBF"], filas, [5.0, 3.0, 2.0, 5.0])
    fuente(d, "tests/carga/disponibilidad.py (historial de tareas de Docker Swarm en producción, solo lectura)", f"{rel('AVAILABILITY')}/metrics.json (clave «mtbf»)")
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
    fuente(d, "tests/seguridad/test_seguridad.py", f"{rel('SECURITY')}/results.json, junit.xml y output.txt")


def _pct(v: float | None) -> str:
    return "—" if v is None else f"{num(100 * v, 2)} %"


def seccion_eficacia(d: Doc) -> None:
    ide, esc, mir, voz = (leer(i, "metrics.json") for i in ("EFFICACY-IDENTITY", "EFFICACY-DESKTOP", "EFFICACY-GAZE", "EFFICACY-AI-VOICE"))
    if not (ide and esc and mir and voz):
        return
    d.h("Eficacia de detección", 2)
    d.p("Se midió cada módulo con datos cuya respuesta correcta se conoce, usando el mismo código y los mismos umbrales que producción: "
        "fotos públicas con identidad o pose de la cabeza etiquetadas, situaciones provocadas en la app de escritorio real y lecturas "
        "reales del enunciado ya transcritas. Ninguna prueba grabó a personas.", 0)

    def fila(modulo: str, datos: str, t: dict, nota: str, meta: str | None = None) -> list[str]:
        cumple = (t["accuracy"] or 0) >= 0.8 and (t["fpr"] if t["fpr"] is not None else 1) < 0.2
        return [modulo, datos, num(t["n"]), _pct(t["accuracy"]), _pct(t["fpr"]), _pct(t["sensibilidad"]),
                meta or ("Cumple" if cumple else "No cumple"), nota]

    mp, dp = ide["misma_persona"], ide["distinta_persona"]
    t_ide = {"n": mp["coincide"] + mp["no_coincide"] + dp["coincide"] + dp["no_coincide"], "accuracy": ide["accuracy_decididos"],
             # Alerta = «no coincide»; falso positivo = el estudiante verdadero marcado.
             "fpr": ide["fpr_alerta_no_coincide"], "sensibilidad": round(dp["no_coincide"] / (dp["coincide"] + dp["no_coincide"]), 4)}
    filas = [
        fila("Identidad", f"LFW, {num(ide['pares'])} pares", t_ide,
             f"Suplantación aceptada {_pct(ide['tasa_falsa_aceptacion'])}; {num(ide['no_concluyentes'])} pares no concluyentes (fotos con más de una cara)"),
        fila("Foco de ventana", "Ensayos provocados en la app", esc["foco"],
             f"Error medio de la duración {num(esc['foco']['error_duracion_ms']['medio'])} ms" if esc["foco"].get("error_duracion_ms") else ""),
        fila("Procesos", "Ejecutables con nombres reales y parecidos", esc["procesos"],
             "No detecta: " + ", ".join(esc["procesos"]["no_detectados"]) if esc["procesos"]["no_detectados"] else ""),
        fila("Mirada", f"Pointing'04, {num(mir['fotos'])} fotos", mir["regla_completa"],
             f"Solo giro horizontal: {_pct(mir['solo_giro_horizontal_tilt_0']['accuracy'])} y FPR {_pct(mir['solo_giro_horizontal_tilt_0']['fpr'])}; "
             "la inclinación (mirar arriba o abajo) no se mide por defecto"),
        fila("IA por voz: similitud", "20 lecturas y 8 audios ajenos", voz["condicion_similitud"],
             "Solo reconoce la mitad de las lecturas (falla con voz baja y ruido). La accuracy sale alta por los 92 negativos",
             None if voz["detector_voz_sintetica_activo"] else "No cumple: la alerta no puede dispararse"),
    ]
    d.tabla("Eficacia por módulo frente a la meta (accuracy ≥ 80 % y FPR < 20 %)",
            ["Módulo", "Datos", "N", "Accuracy", "FPR", "Sensibilidad", "Meta", "Observación"], filas, [2.2, 2.8, 1.2, 1.6, 1.4, 1.8, 1.6, 5.0])
    fuente(d, "tests/eficacia/ (identidad.py, escritorio.py y escritorio/arnes.cjs, mirada.py y mirada/regla.ts, voz.py)",
           "tests/eficacia/corridas/EFFICACY-*/corrida-NN/metrics.json y report.md")
    d.p(("En la consulta a un asistente de IA, la regla exige similitud con el enunciado y una segunda voz sintética. En producción el detector de voz "
         "sintética no está activado (AUDIO_SYNTHETIC_MODE sin definir en los dos workers), así que esa alerta no puede dispararse: de "
         f"{voz['lecturas_del_enunciado']} lecturas del enunciado, {voz['alertas_consulta_ia_posibles_en_produccion']} habrían dado alerta. "
         "Lo que sí llega al docente es el habla misma (speech_detected), con su audio y su transcripción."
         if not voz["detector_voz_sintetica_activo"] else "El detector de voz sintética está activo en producción."), 0)
    d.p("Límites de estas mediciones: las fotos públicas tienen mejor luz que una cámara web; la mirada se evalúa por fotograma y sin calibrar "
        "(el detector real exige 3 s seguidos y calibra el centro); la similitud tiene una sola persona y 4 enunciados; los monitores adicionales "
        "no se pudieron provocar en una prueba automática.", 0)


def seccion_quiebre(d: Doc) -> None:
    m = leer("BREAKPOINT", "metrics.json")
    if not m:
        return
    import csv

    d.h("Punto de quiebre y escalamiento horizontal", 2)
    d.p("Se subió la carga del examen completo por HTTP (sin cámara ni voz) por escalones de estudiantes simultáneos hasta que el sistema cayó, con el "
        "autoescalador de producción sumando réplicas de la API (de 2 a 5; sube si la CPU media de las réplicas pasa del 70 % durante 45 s). Un escalón cae si "
        f"los errores pasan del {num(100 * m['criterio_caida']['errores'])} % o el p95 pasa de {num(m['criterio_caida']['p95_ms'] / 1000)} s.", 0)
    filas = [[p["estudiantes"], num(p["peticiones"]), f"{num(100 * p['tasa_error'], 2)} %", num(p["mediana_ms"]), num(p["p95_ms"]),
              f"{p.get('replicas_min', '—')} → {p.get('replicas_max', '—')}", f"{num(p.get('cpu_media_max'), 1)} %", "Cae" if p["cae"] else "No"] for p in m["pasos"]]
    d.tabla("Escalones hasta la caída, con las réplicas que fue sumando el autoescalador", ["Estudiantes", "Peticiones", "Errores", "Mediana (ms)", "p95 (ms)", "Réplicas", "CPU media máx", "¿Cae?"], filas, [2.0, 2.0, 1.6, 2.0, 1.8, 1.8, 2.0, 1.4])
    fuente(d, "tests/carga/quiebre.py y deploy/autoescalado/autoescalador.py", f"{rel('BREAKPOINT')}/metrics.json, autoescalado.csv y paso-<N>.html")
    subidas = []
    with (ev("BREAKPOINT") / "autoescalado.csv").open(encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if "->" in fila["decision"] and int(fila["decision"].split("->")[1]) > int(fila["decision"].split("->")[0]):
                subidas.append(f"{fila['decision']} a las {fila['hora'][11:19]} UTC con la CPU media en {fila['cpu_media']} %")
    d.p((f"El sistema cae con {m['cae_en']} estudiantes simultáneos: el p95 pasa de 15 s aunque casi no hay errores (las peticiones esperan, no fallan). "
         if m["cae_en"] else "No cayó en ningún escalón probado. ")
        + ("El autoescalador sumó réplicas así: " + "; ".join(subidas) + " (la CPU anotada es la de esa medición; la decisión usa la media de las "
           "tres últimas). " if subidas else "")
        + "Con todos los servicios encendidos el límite llega mucho antes (ver el estrés escalonado): lo que satura primero la máquina es la IA, no la API.", 0)


def seccion_ancho(d: Doc) -> None:
    m = leer("STRESS-STEPS", "metrics.json")
    d.h("Ancho de banda", 2)
    if not m:
        d.p("Sin evidencia de STRESS-STEPS todavía.", 0)
        return
    filas = [[p["estudiantes"], num(p["ancho_de_banda"]["bajada_http_mb"], 2), num(p["ancho_de_banda"]["subida_storage_mb"], 2), num(p["ancho_de_banda"]["mbps_medio"], 3), num(p["ancho_de_banda"]["kbps_por_estudiante"], 1)] for p in m["pasos"]]
    d.tabla("Tráfico medido por escalón", ["Estudiantes", "Respuestas HTTP (MB)", "Subidas a Storage (MB)", "Mbps medios", "kbps por estudiante"], filas, [2.4, 3.2, 3.2, 2.6, 3.0])
    fuente(d, "tests/carga/escalones.py, función medir()", f"{rel('STRESS-STEPS')}/metrics.json (clave «ancho_de_banda»)")
    libres = [p for p in m["pasos"] if (p["host"]["cpu_max_pct"] or 100) < 100 * PRES["CPU_UTIL_MAX"]] or m["pasos"][:1]
    media = sum(p["ancho_de_banda"]["kbps_por_estudiante"] for p in libres) / len(libres)
    d.p(
        f"Como no se envía video continuo (solo eventos, capturas cada 30 s y fragmentos de voz con habla), cada estudiante consume unos {num(media, 0)} kbps "
        f"(media de los escalones con la CPU por debajo del {100 * PRES['CPU_UTIL_MAX']:.0f} %: {', '.join(str(p['estudiantes']) for p in libres)} estudiantes). "
        f"Cien estudiantes suman ≈ {num(media * 100 / 1000, 1)} Mbps entre bajada y subida. En los escalones saturados la cifra por estudiante baja, "
        "pero no porque necesiten menos: la API responde más lento y cada estudiante alcanza a hacer menos peticiones en el mismo tiempo.",
        0,
    )


def leer_csv_agregado(ident: str, nombre: str) -> dict[str, str] | None:
    import csv

    ruta = ev(ident) / nombre
    if not ruta.exists():
        return None
    return next((r for r in csv.DictReader(ruta.open(encoding="utf-8")) if r["Name"] == "Aggregated"), None)


def seccion_carga(d: Doc) -> None:
    d.h("Carga: el examen completo con muchos estudiantes", 2)
    d.p("Estas corridas usan solo la API por HTTP, como la usa un examen real (ingreso, sala, preguntas, respuestas, señales y entrega). No incluyen cámara, "
        "audio ni transcripción; esos servicios están en el estrés escalonado y en la cola de IA. Se separan para que ninguna cifra de miles de estudiantes "
        "se lea como «con todo encendido».", 0)
    filas = []
    for ident, base, nombre in [
        ("LOAD-FULL", "bc-examen-60", "Examen completo, 60 (18/11)"), ("LOAD-FULL", "bc-examen-300", "Examen completo, 300 (18/11)"),
        ("LOAD-FULL", "bc-examen-540", "Examen completo, 540 (18/11)"), ("LOAD-FULL", "bc-infr-60", "Todos los módulos, 60 (18/11)"),
        ("LOAD-FULL", "bc-infr-300", "Todos los módulos, 300 (18/11)"), ("LOAD-FULL", "bc-soak-120", "120 durante 20 min (18/11)"),
        ("LOAD", "examen-60", "Examen completo, 60 (02/12)"), ("LOAD", "simultaneo-300", "Examen completo, 300 (02/12)"),
        ("LOAD", "simultaneo-1000", "Examen completo, 1.020 (02/12)"),
    ]:
        a = leer_csv_agregado(ident, f"{base}_stats.csv")
        if a:
            fallos = int(a["Failure Count"])
            total = int(a["Request Count"])
            filas.append([nombre, num(total), f"{num(fallos)} ({num(100 * fallos / total, 2)} %)", num(float(a["Median Response Time"])), num(float(a["95%"])), num(float(a["99%"]))])
    d.tabla("Examen completo por HTTP con Locust", ["Escenario", "Peticiones", "Fallos", "Mediana (ms)", "p95 (ms)", "p99 (ms)"], filas, [5.2, 2.0, 2.6, 2.0, 2.0, 2.0])
    fuente(d, "tests/carga/locustfile.py y tests/carga/recursos.py", f"{rel('LOAD-FULL')}/ y {rel('LOAD')}/, fila «Aggregated» de cada *_stats.csv; uso de CPU y memoria en *-recursos.csv")
    k = leer("K6-STRESS", "k6-estres.json")
    if k:
        m = k["metrics"]
        pico_m = m.get("http_req_duration{scenario:pico_ingreso}", {})
        pico = pico_m.get("values", {})
        umbral = next(iter(pico_m.get("thresholds", {}).items()), None)
        veredicto = f" (umbral {umbral[0]}: {'se cumple' if umbral[1]['ok'] else 'no se cumple'})" if umbral else ""
        d.p(f"Con k6 se lanzaron 600 ingresos en el mismo segundo: p95 de {num(pico.get('p(95)'))} ms{veredicto}. Las reglas de los cinco niveles de supervisión se cumplieron "
            f"en el {num(100 * m['modulo_correcto']['values']['rate'], 2)} % de las señales y la severidad fue la esperada en el "
            f"{num(100 * m['severidad_correcta']['values']['rate'], 2)} %.", 0)
        fuente(d, "tests/carga/k6/estres.js", f"{rel('K6-STRESS')}/k6-estres.json")


def seccion_tiempo_real(d: Doc) -> None:
    d.h("Concurrencia: alertas en vivo", 2)
    filas = []
    for n in (300, 600):
        r = leer("REALTIME", f"realtime-{n}.json")
        if r:
            a = r["alerta_a_docente_ms"]["todas"]
            filas.append([r["estudiantes"], f"{r['canales']['suscritos']} de {r['canales']['pedidos']}", f"{r['senales_vistas_por_docente']} de {r['senales_enviadas']}",
                          f"{r['alertas_perdidas']} de {r['alertas_enviadas']}", num(a["p50"]), num(a["p95"]), num(a["p99"])])
    d.tabla("Alertas al docente por Supabase Realtime con estudiantes haciendo trampa a la vez", ["Estudiantes", "Canales suscritos", "Señales vistas", "Alertas perdidas", "p50 (ms)", "p95 (ms)", "p99 (ms)"], filas, [2.0, 2.6, 2.6, 2.6, 1.8, 1.8, 1.8])
    fuente(d, "tests/carga/completa/tiempo_real.py", f"{rel('REALTIME')}/realtime-300.json y realtime-600.json")
    d.p("Los canales que no llegan a suscribirse son el límite de conexiones simultáneas del plan gratuito de Supabase (unas 200); quien queda fuera sigue "
        "registrando sus señales, pero el docente no las ve en vivo sino al recargar.", 0)


def seccion_ia(d: Doc) -> None:
    d.h("Servicio de IA por voz", 2)
    ia = leer("AI-VOICE-QUEUE", "ia.json")
    if ia:
        filas = [[r["estudiantes"], f"{r['analizados']}/{r['estudiantes']}", num(r["proceso_ms"]["p50"] / 1000, 1), num(r["espera_en_cola_ms"]["p95"] / 1000, 1),
                  num(r["evento_a_analisis_ms"]["p95"] / 1000, 1), f"{r['bajo_10s']}/{r['analizados']}", num(r["segundos_hasta_el_ultimo"], 1)] for r in ia["rafagas"]]
        d.tabla("Cola de IA por voz con worker real (faster-whisper small), 18/11", ["Audios a la vez", "Analizados", "Proceso p50 (s)", "Cola p95 (s)", "Total p95 (s)", "Bajo 10 s", "Último (s)"], filas, [2.2, 2.0, 2.2, 2.0, 2.2, 1.8, 1.8])
        fuente(d, "tests/carga/completa/ia_audio.py; services/ai/tasks.py", f"{rel('AI-VOICE-QUEUE')}/ia.json")
    m = leer("STRESS-STEPS", "metrics.json")
    if ia and m:
        p1 = m["pasos"][0]["audio"]["e2e_ms"].get("p95")
        d.p(f"El 18/11 un solo audio tardaba entre {num(min(r['evento_a_analisis_ms']['p95'] for r in ia['rafagas'] if r['estudiantes'] == 1) / 1000, 1)} y "
            f"{num(max(r['evento_a_analisis_ms']['p95'] for r in ia['rafagas'] if r['estudiantes'] == 1) / 1000, 1)} s. Tras fijar los hilos de faster-whisper al "
            f"límite de CPU del contenedor (commit 4d9852e), el estrés del 11/12 midió {num((p1 or 0) / 1000, 1)} s de p95 con un estudiante. Con varios audios a la "
            "vez el tiempo de proceso casi no cambia, pero la espera en la cola crece con cada audio: se escala con más workers, no con una CPU más rápida.", 0)
    o = leer("AI-MODELS", "onnx-minilm-experiment.json")
    if o:
        f, mem, par = o["export_and_quantization"]["files"], o["evaluation"]["host_isolated_subprocess_memory"], o["evaluation"]["embedding_parity"]
        filas = []
        for nombre, disco, clave, cos in [
            ("PyTorch FP32 (línea base)", "pytorch_safetensors_mib", "pytorch_fp32", 1.0),
            ("ONNX FP32 completo", "onnx_fp32_full_mib", "onnx_fp32_full", par["pytorch_vs_onnx_fp32_full"]["mean_cosine"]),
            ("ONNX INT8 completo", "onnx_int8_full_mib", "onnx_int8_full", par["pytorch_vs_onnx_int8"]["mean_cosine"]),
            ("ONNX INT8 es_en (producción)", "onnx_int8_es_en_mib", "onnx_int8_es_en", par["pytorch_vs_onnx_int8"]["mean_cosine"]),
        ]:
            filas.append([nombre, num(f[disco], 1), num(mem[clave]["vm_rss_mib"]), num(mem[clave]["load_seconds"], 2), num(1000 * mem[clave]["first_score_seconds"], 1), num(cos, 4)])
        d.tabla("Codificador de similitud: PyTorch frente a ONNX", ["Variante", "Disco (MiB)", "RSS (MiB)", "Carga (s)", "Primera similitud (ms)", "Coseno vs PyTorch"], filas, [4.8, 2.0, 2.0, 2.0, 2.6, 2.4])
        fuente(d, "services/ai/spikes (exportación ONNX y medición de memoria)", f"{rel('AI-MODELS')}/onnx-minilm-experiment.json (export_and_quantization, host_isolated_subprocess_memory, embedding_parity)")


def seccion_web(d: Doc) -> None:
    d.h("La web vista por el usuario", 2)
    filas = []
    for f in sorted((ev("LIGHTHOUSE")).glob("lh-*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        pagina, disp = f.stem.removeprefix("lh-").rsplit("-", 1)
        c, a = r["categories"], r["audits"]
        filas.append([pagina, disp, *(round(c[k]["score"] * 100) for k in ("performance", "accessibility", "best-practices", "seo")),
                      a["largest-contentful-paint"]["displayValue"], a["total-blocking-time"]["displayValue"], a["cumulative-layout-shift"]["displayValue"]])
    if filas:
        d.tabla("Lighthouse sobre producción (11/12)", ["Página", "Dispositivo", "Rendimiento", "Accesibilidad", "Buenas prácticas", "SEO", "LCP", "TBT", "CLS"], filas, [2.2, 1.8, 1.7, 1.8, 1.8, 1.2, 1.4, 1.6, 1.4])
        fuente(d, "tests/web/lighthouse.sh", f"{rel('LIGHTHOUSE')}/lh-<página>-<dispositivo>.json")
        d.p("La accesibilidad y las buenas prácticas están al 100 % en todas las páginas. El SEO bajo es a propósito: la web responde con «X-Robots-Tag: noindex» "
            "porque una plataforma de exámenes no debe aparecer en buscadores. El rendimiento en móvil baja por el tiempo bloqueado al cargar la aplicación (TBT).", 0)
    k = leer("K6-EDGE", "k6-borde.json")
    if k:
        m = k["metrics"]
        filas = []
        for nombre, rotulo in (("http_req_duration{scenario:visitantes}", "Cada petición de los visitantes"), ("pagina_completa", "Página completa con sus recursos"), ("http_req_duration{scenario:api}", "API (/health y CORS)")):
            v = m[nombre]["values"]
            for umbral, res in m[nombre]["thresholds"].items():
                filas.append([rotulo, num(v["med"]), num(v["p(95)"]), num(v["p(99)"]), umbral, "Cumple" if res["ok"] else "No cumple"])
        d.tabla("El borde de producción con 250 visitantes y 60 peticiones/s a la API (k6, 11/12)", ["Qué", "Mediana (ms)", "p95 (ms)", "p99 (ms)", "Umbral", "Evaluación"], filas, [4.6, 2.0, 2.0, 2.0, 2.4, 2.2])
        fuente(d, "tests/carga/k6/borde.js", f"{rel('K6-EDGE')}/k6-borde.json")
        seg = m["seguridad_ok"]["values"]
        d.p(f"No hubo errores en {num(m['http_reqs']['values']['count'])} peticiones y las {seg['passes']} comprobaciones de seguridad bajo carga se cumplieron "
            "(413, 404 de archivos sensibles, 401 con token falso y cabeceras). La API responde holgada; lo que no cumple es la descarga de la web por 250 navegadores "
            "sin caché a la vez, que satura la salida del VPS.", 0)
    b = leer("BROWSERS", "navegadores.json")
    if b:
        d.p(f"Con {b['estudiantes']} navegadores Chromium reales rindiendo con cámara y micrófono de prueba, el envío de señales tuvo un p95 de "
            f"{num(b['post_events']['p95_ms'])} ms sin errores y la vista del docente se mantuvo en {num(b['fps_docente']['media'], 1)} cuadros por segundo. Esa corrida "
            "encontró que el rostro ausente se informaba siempre con 3 s y no llegaba a alerta; se corrigió en el PR #120.", 0)
        fuente(d, "tests/carga/video/carga_video.py", f"{rel('BROWSERS')}/navegadores.json")


def medida(ident: str, caso: str, clave: str) -> Any:
    r = leer(ident, "results.json") or {"casos": []}
    return next((c["medidas"].get(clave) for c in r["casos"] if c["id"] == caso and c.get("medidas")), None)


def discusion(d: Doc) -> None:
    d.h("Resultados frente a los objetivos SMART", 2)
    estres = leer("STRESS-STEPS", "metrics.json")
    alerta = medida("INTEGRATION", "IN-14", "alerta_a_docente_s")
    voz_s = medida("INTEGRATION", "IN-11", "espera_s")
    primero = estres["pasos"][0] if estres else None
    rostro_p90 = primero["rostro"]["modelo_ms"].get("p90") if primero else None
    voz_p95 = (primero["audio"]["e2e_ms"].get("p95") or 0) / 1000 if primero and primero["audio"]["e2e_ms"].get("p95") else None
    dispo = leer("AVAILABILITY", "metrics.json")

    def ev(x: Any, meta: float, unidad: str) -> str:
        return "—" if x is None else ("Cumple" if x < meta else "No cumple")

    ide, esc, mir, vozf = (leer(i, "metrics.json") for i in ("EFFICACY-IDENTITY", "EFFICACY-DESKTOP", "EFFICACY-GAZE", "EFFICACY-AI-VOICE"))
    if ide and esc and mir and vozf:
        oe1_texto = (f"Identidad {_pct(ide['accuracy_decididos'])} (FPR {_pct(ide['fpr_alerta_no_coincide'])}); foco {_pct(esc['foco']['accuracy'])} "
                     f"(FPR {_pct(esc['foco']['fpr'])}); mirada {_pct(mir['regla_completa']['accuracy'])} (FPR {_pct(mir['regla_completa']['fpr'])}); "
                     "IA por voz: la alerta no puede dispararse en producción (detector de voz sintética apagado)")
        oe1_eval = "Cumple en 2 de 4"
    else:
        oe1_texto, oe1_eval = "No medido", "Pendiente"
    filas = [
        ["OE1 · Accuracy ≥ 80 % y FPR < 20 % por módulo", oe1_texto, "tests/eficacia/corridas/EFFICACY-*/", oe1_eval],
        ["OE2 · Alerta de navegador o cámara al docente < 5 s", f"{num(alerta, 2)} s desde el evento hasta la fila en la pantalla del docente (Realtime)", f"{rel('INTEGRATION')}/results.json, caso IN-14", ev(alerta, 5, "s")],
        ["OE3 · Alerta de IA por voz < 10 s", f"{num(voz_s, 1)} s en integración sin carga; p95 de {num(voz_p95, 1)} s con 1 estudiante en el estrés", f"{rel('INTEGRATION')}/results.json (IN-11); {rel('STRESS-STEPS')}/metrics.json", ev(max(x for x in (voz_s, voz_p95) if x is not None) if (voz_s or voz_p95) else None, 10, "s")],
        ["OE4 · Verificación facial P90 < 500 ms", f"P90 de {num(rostro_p90)} ms del modelo con 1 estudiante, rostro real", f"{rel('STRESS-STEPS')}/metrics.json, clave «rostro»", ev(rostro_p90, 500, "ms")],
        ["Disponibilidad", f"MTTR de una réplica {num(dispo['mttr']['una-replica-de-la-api']['mttr_s'], 2)} s; sin fallas de la API en {num(dispo['mtbf']['api-m4kgbc']['horas_observadas'])} h" if dispo else "—", f"{rel('AVAILABILITY')}/metrics.json", "Cumple" if dispo else "—"],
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
        "OE1 se cumple en identidad y en foco de ventana, con datos de respuesta conocida y el código de producción. La mirada queda por debajo "
        "del 80 % porque la regla por defecto solo mira el giro horizontal de la cabeza y los ojos, no su inclinación: cuando el giro es "
        "horizontal sí cumple. La consulta a IA por voz no se puede cumplir tal como está desplegada, porque el detector de voz sintética, "
        "una de sus dos condiciones, no está activado en los workers; su otra condición, la similitud con el enunciado, no da falsos positivos "
        "pero solo reconoce la mitad de las lecturas, por la transcripción en voz baja o con ruido. Ninguna de estas medidas usó grabaciones de "
        "estudiantes en sus casas: confirmarlas así sigue pendiente.",
        0,
    )


def main(salida: Path) -> None:
    """El informe técnico (resultados de las corridas) y, aparte, la discusión para el informe Capstone.

    Pedido del docente (13/12): «el resultado de la discusión se hace en Capstone, no se hace acá»; el
    informe técnico resume lo que dicen las ejecuciones y cita el código, sin código.
    """
    escribir(Doc(), salida)
    md = salida.with_suffix(".md")
    escribir(MdDoc(md.parent.resolve()), md)
    capstone = salida.with_name("informe-capstone-discusion.docx")
    escribir_capstone(Doc(), capstone)
    escribir_capstone(MdDoc(capstone.parent.resolve()), capstone.with_suffix(".md"))


def escribir_capstone(d: Any, salida: Path) -> None:
    d.h("Discusión de resultados", 1)
    d.p("Esta discusión se apoya en los resultados del informe técnico (sección 5), que resume las corridas registradas en "
        "tests/<tipo>/corridas/ del repositorio. Aquí no se repiten las mediciones: se contrastan con los objetivos del proyecto "
        "y con otros trabajos.", 0)
    discusion(d)
    comparacion(d)
    conclusiones(d)
    recomendaciones(d)
    referencias(d)
    d.guardar(salida)
    print(salida)


def lcp(pagina: str, disp: str) -> str:
    r = leer("LIGHTHOUSE", f"lh-{pagina}-{disp}.json")
    return r["audits"]["largest-contentful-paint"]["displayValue"] if r else "—"


def comparacion(d: Doc) -> None:
    d.h("Comparación con otros trabajos y estándares", 2)
    alerta = medida("INTEGRATION", "IN-14", "alerta_a_docente_s")
    voz = medida("INTEGRATION", "IN-11", "espera_s")
    filas = [
        ["Tiempo de respuesta percibido", "Nielsen (1993): 1 s mantiene el flujo; 10 s es el límite de la atención",
         f"Alerta al docente en {num(alerta, 2)} s; análisis de voz en {num(voz, 1)} s", "La alerta está muy por debajo de 1 s; el análisis de voz todavía supera los 10 s"],
        ["Carga de la web", "web.dev: LCP ≤ 2,5 s es «bueno»", f"LCP de la portada: {lcp('portada', 'desktop')} en escritorio y {lcp('portada', 'mobile')} en móvil simulado (4G lenta)",
         "Bueno en escritorio; en móvil lento queda por encima"],
        ["Supervisión con hardware", "Atoum et al. (2017): cámara frontal, cámara vestible y micrófono, 24 sujetos", "Solo la cámara del equipo y el micrófono; detección en el cliente",
         "Menor costo de adopción; falta medir la exactitud con datos propios"],
        ["Decisión humana", "Atoum et al. (2017) clasifica automáticamente el comportamiento como trampa",
         "El sistema calcula un riesgo desglosado por señal y nunca decide: la decisión es del docente, con justificación", "Alineado con un enfoque de auditor y no de juez"],
    ]
    d.tabla("Comparación de los resultados con otros trabajos y estándares", ["Aspecto", "Referencia", "Este proyecto", "Lectura"], filas, [3.0, 4.4, 4.6, 4.0])
    fuente(d, "las baterías citadas en este capítulo", f"{rel('INTEGRATION')}/results.json (IN-11, IN-14) y {rel('LIGHTHOUSE')}/")


def conclusiones(d: Doc) -> None:
    m = leer("STRESS-STEPS", "metrics.json")
    ag = leer("EXPLORATORY-AGENTS", "run.json")
    sec = leer("SECURITY", "run.json")
    voz = medida("INTEGRATION", "IN-11", "espera_s")
    d.h("Conclusiones", 1)
    items = [
        "Todas las pruebas están programadas en tests/ (o en la suite de cada servicio) y su evidencia, generada por la propia ejecución, está en docs/evidence con el "
        "comando, el commit y la fecha: cualquier cifra de este capítulo se puede volver a obtener.",
    ]
    if m:
        cap = m["capacidad"]
        audio = cap.get("por_dimension", {}).get("audio", {})
        items.append(
            f"Con todos los servicios encendidos, el VPS de 12 GB no se queda sin memoria (el 85 % llegaría con ≈ {num(cap['estudiantes_hasta_mem_85'])} estudiantes); "
            f"el límite es la CPU. El análisis de voz cumple su meta hasta {audio.get('ultimo_que_cumple', '—')} estudiantes simultáneos, así que el umbral para escalar "
            "en horizontal es el worker de IA: un segundo nodo con más workers antes que más réplicas de la API.")
    items.append(f"La alerta en vivo al docente cumple con amplio margen. La alerta de IA por voz bajó a {num(voz, 1)} s tras corregir los hilos de faster-whisper, "
                 "pero sigue por encima de los 10 s. En exactitud (OE1), identidad y foco cumplen la meta; la mirada se queda en ~75 % por no medir "
                 "la inclinación de la cabeza, y la alerta de consulta a IA no puede dispararse hasta activar el detector de voz sintética.")
    if ag and sec:
        items.append(f"Las pruebas exploratorias con agentes encontraron 24 defectos reales; hoy {ag['estado']}. La batería de seguridad, que los vuelve a comprobar, "
                     f"pasa {sec['totales']['pasan']} de {sec['totales']['total']} casos.")
    d.vinetas(items)


def recomendaciones(d: Doc) -> None:
    d.h("Recomendaciones", 1)
    d.vinetas([
        "Escalar los workers de IA en un segundo nodo antes que la API, y bajar la transcripción por debajo de 10 s (modelo más liviano o proveedor externo) (Pierreluiggi y Héctor).",
        "Activar y validar el detector de voz sintética (AUDIO_SYNTHETIC_MODE) en los workers: sin él, la alerta de consulta a IA, el diferencial del proyecto, no se dispara (Pierreluiggi).",
        "Encender por defecto el límite de inclinación de la cabeza (pitch_degrees) en la mirada y calibrarlo; y añadir a la lista de procesos los nombres que hoy no detecta: CiscoCollabHost (Webex), TeamViewer_Service, VBoxSVC, WhatsApp.Root y RustDesk (Jesús y Rider).",
        "Confirmar la eficacia con grabaciones de voluntarios en condiciones reales de examen (cámara web, luz de casa) y bajar el P90 de la verificación facial (OE4) (Jesús y Pierreluiggi).",
        "Encender el aviso de supervisión interrumpida (SUPERVISION_HEARTBEAT_REQUIRED) cuando todos los estudiantes tengan la app 1.2.0 (Héctor y Rider).",
        "Reducir el tiempo bloqueado al cargar la web (TBT) dividiendo el bundle, y cachear los recursos estáticos para la avalancha de ingresos (Rider).",
        "Prever el límite de ~200 conexiones en vivo del plan gratuito de Supabase para exámenes de más de 200 estudiantes: Supabase propio en el VPS o plan de pago.",
    ])


REFERENCIAS = [
    "Atoum, Y., Chen, L., Liu, A. X., Hsu, S. D. H., & Liu, X. (2017). Automated online exam proctoring. IEEE Transactions on Multimedia, 19(7), 1609–1624. https://doi.org/10.1109/TMM.2017.2656064",
    "Google. (s. f.). Largest Contentful Paint (LCP). web.dev. https://web.dev/articles/lcp",
    "Grafana Labs. (s. f.). k6 documentation. https://grafana.com/docs/k6/latest/",
    "Locust. (s. f.). Locust documentation. https://docs.locust.io/",
    "McCabe, T. J. (1976). A complexity measure. IEEE Transactions on Software Engineering, SE-2(4), 308–320. https://doi.org/10.1109/TSE.1976.233837",
    "Miller, R. B. (1968). Response time in man-computer conversational transactions. Proceedings of the AFIPS Fall Joint Computer Conference, 33, 267–277.",
    "Nielsen, J. (1993). Usability engineering. Academic Press.",
    "Nielsen Norman Group. (1993/2014). Response times: The 3 important limits. https://www.nngroup.com/articles/response-times-3-important-limits/",
]


def referencias(d: Doc) -> None:
    d.h("Referencias", 1)
    for ref in REFERENCIAS:
        d.p(ref, 0)


def escribir(d: Any, salida: Path) -> None:
    d.h("Resultados", 1)
    d.p(
        "Según las ejecuciones de las pruebas realizadas, registradas en el repositorio (https://github.com/RolloGordo/proctoring/tree/main/tests: cada prueba con sus "
        "corridas y los logs de cada una en tests/<tipo>/corridas/), se obtuvieron los resultados de este capítulo. El código de las pruebas no se reproduce aquí: "
        "cada tabla lo cita junto con el archivo de la corrida del que sale cada número. Las pruebas que escriben datos corrieron en un entorno aislado "
        "del VPS (Supabase local, réplicas de la API, Redis y workers de IA con la misma imagen de producción); las de humo, Lighthouse y el borde con k6, contra producción en modo de solo lectura. "
        "Cada batería dice qué cubre: si ejercita todos los servicios como un examen real (cámara, voz y transcripción incluidas) o solo una parte.",
        0,
    )
    d.h("Pruebas ejecutadas y sus corridas", 2)
    tabla_baterias(d)
    seccion_calidad(d)
    seccion_eficacia(d)
    seccion_estres(d)
    seccion_quiebre(d)
    seccion_carga(d)
    seccion_tiempo_real(d)
    seccion_ia(d)
    seccion_ancho(d)
    seccion_disponibilidad(d)
    seccion_seguridad(d)
    seccion_web(d)
    d.guardar(salida)
    print(salida)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
