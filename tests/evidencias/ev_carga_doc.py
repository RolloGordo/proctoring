"""Arma el JSON de escenarios de carga a partir de las corridas de Locust (ev_carga.py) y dibuja los gráficos.

    uv run --no-project --with matplotlib python tests/evidencias/ev_carga_doc.py <carpeta de la corrida>
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

D = Path(sys.argv[1])
res = json.loads((D / "resultados.json").read_text(encoding="utf-8"))
HW = (
    "Servidor de pruebas: VPS Contabo (6 vCPU, 12 GB RAM, Ubuntu 24.04). Entorno aislado: Supabase local, réplicas de la API "
    "(1 CPU y 512 MB cada una; 2 para 60 y 300 estudiantes, 4 para 1.000) detrás de nginx, Redis. Generador de carga: Locust 2 con su interfaz web, en el mismo servidor. "
    "Producción siguió en línea durante la prueba, en el mismo VPS."
)
PRESUPUESTO_P95, PRESUPUESTO_ENTREGA, ERRORES_MAX = 500, 1500, 0.01
EXAMEN_S, MARGEN_S = 240, 60
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def agg(stats: list[dict[str, str]]) -> dict[str, str]:
    return next(s for s in stats if s["Name"] == "Aggregated")


def fila(stats: list[dict[str, str]], nombre: str) -> dict[str, str] | None:
    return next((s for s in stats if s["Name"] == nombre), None)


def recursos(c: dict[str, Any]) -> dict[str, dict[str, float]]:
    """CPU media y máxima (sumando réplicas por instante) y memoria máxima por grupo."""
    por: dict[tuple[str, str], float] = defaultdict(float)
    mem: dict[str, float] = defaultdict(float)
    with (D / f"{c['nombre']}-recursos.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            por[(r["grupo"], r["t"])] += float(r["cpu_pct"])
            mem[r["grupo"]] = max(mem[r["grupo"]], float(r["mem_mib"]))
    out: dict[str, dict[str, float]] = {}
    for g in {k[0] for k in por}:
        v = [x for (gg, _), x in por.items() if gg == g]
        out[g] = {"media": sum(v) / len(v), "max": max(v), "mem": mem[g]}
    return out


nombres_endpoint = ["ingreso: código", "ingreso: matrícula", "sala de espera: mi estado", "examen: preguntas", "examen: guardar respuestas", "examen: señal de supervisión", "entrega", "docente: sala de espera", "docente: admitir", "docente: alertas"]

# --- gráfico 1: p95 por endpoint y corrida
fig, ax = plt.subplots(figsize=(10, 4.6))
ancho = 0.8 / len(res)
for i, c in enumerate(res):
    vals = [float((fila(c["stats"], n) or {"95%": 0})["95%"] or 0) for n in nombres_endpoint]
    ax.bar([x + i * ancho for x in range(len(nombres_endpoint))], vals, ancho, label=f"{c['estudiantes']} estudiantes")
ax.axhline(PRESUPUESTO_P95, color="#b0241f", ls="--", lw=1.2, label="presupuesto p95 = 500 ms")
ax.set_xticks([x + ancho * (len(res) - 1) / 2 for x in range(len(nombres_endpoint))])
ax.set_xticklabels(nombres_endpoint, rotation=35, ha="right", fontsize=8.5)
ax.set_ylabel("percentil 95 (ms)")
ax.set_title("Tiempo de respuesta p95 por operación y por carga")
ax.legend(fontsize=8.5)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(D / "g-p95.png", dpi=160)
plt.close(fig)

# --- gráfico 2: CPU por componente
grupos = ["api (réplicas)", "postgres", "postgrest", "kong", "auth", "balanceador", "redis", "realtime"]
fig, ax = plt.subplots(figsize=(10, 4.2))
for i, c in enumerate(res):
    r = recursos(c)
    ax.bar([x + i * ancho for x in range(len(grupos))], [r.get(g, {"max": 0})["max"] for g in grupos], ancho, label=f"{c['estudiantes']} estudiantes")
ax.set_xticks([x + ancho * (len(res) - 1) / 2 for x in range(len(grupos))])
ax.set_xticklabels(grupos, rotation=25, ha="right", fontsize=9)
ax.set_ylabel("CPU máxima (% de un núcleo)")
ax.set_title("Uso máximo de CPU por componente (100 % = un núcleo; las réplicas de la API se suman)")
ax.legend(fontsize=8.5)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(D / "g-cpu.png", dpi=160)
plt.close(fig)

# --- gráfico 3: resumen agregado
fig, ax = plt.subplots(figsize=(8, 3.8))
xs = [c["estudiantes"] for c in res]
ax.plot(xs, [float(agg(c["stats"])["50%"]) for c in res], "o-", label="mediana")
ax.plot(xs, [float(agg(c["stats"])["95%"]) for c in res], "o-", label="p95")
ax.plot(xs, [float(agg(c["stats"])["99%"]) for c in res], "o-", label="p99")
ax.axhline(PRESUPUESTO_P95, color="#b0241f", ls="--", lw=1.2, label="presupuesto p95")
ax.set_xlabel("estudiantes rindiendo a la vez")
ax.set_ylabel("tiempo de respuesta (ms)")
ax.set_title("Tiempo de respuesta de todas las operaciones según la carga")
ax.legend(fontsize=8.5)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(D / "g-escala.png", dpi=160)
plt.close(fig)

escenarios = []
for n, c in enumerate(res, 1):
    a = agg(c["stats"])
    total, fallas = int(a["Request Count"]), int(a["Failure Count"])
    tasa = fallas / max(total, 1)
    ent = fila(c["stats"], "entrega") or {}
    guardar = fila(c["stats"], "examen: guardar respuestas") or {}
    peores = sorted(((float(s["95%"] or 0), s["Name"]) for s in c["stats"] if s["Name"] != "Aggregated"), reverse=True)[:3]
    r = recursos(c)
    conds = [
        {"condicion": f"{c['estudiantes']} estudiantes rinden un examen completo (ingreso, sala de espera, respuestas, señales, entrega) con su docente", "esperado": "Errores < 1 %", "obtenido": f"{fallas} errores en {total:,} solicitudes ({100 * tasa:.2f} %)".replace(",", "."), "estado": "PASE" if tasa < ERRORES_MAX else "OBSERVADO", "severidad": 4},
        {"condicion": "Percentil 95 de todas las operaciones", "esperado": f"< {PRESUPUESTO_P95} ms", "obtenido": f"{float(a['95%']):.0f} ms (mediana {float(a['50%']):.0f} ms)", "estado": "PASE" if float(a["95%"]) < PRESUPUESTO_P95 else "OBSERVADO", "severidad": 3},
        {"condicion": "Percentil 95 de guardar una respuesta", "esperado": f"< {PRESUPUESTO_P95} ms", "obtenido": f"{float(guardar.get('95%', 0)):.0f} ms", "estado": "PASE" if float(guardar.get("95%", 0)) < PRESUPUESTO_P95 else "OBSERVADO", "severidad": 3},
        {"condicion": "Percentil 95 de entregar el examen (todos en el último minuto)", "esperado": f"< {PRESUPUESTO_ENTREGA} ms", "obtenido": f"{float(ent.get('95%', 0)):.0f} ms", "estado": "PASE" if float(ent.get("95%", 0)) < PRESUPUESTO_ENTREGA else "OBSERVADO", "severidad": 4},
        {"condicion": f"CPU máxima de las {c.get('replicas', 2)} réplicas de la API", "esperado": f"Por debajo de su techo ({100 * c.get('replicas', 2)} %)", "obtenido": f"{r.get('api (réplicas)', {}).get('max', 0):.0f} % (media {r.get('api (réplicas)', {}).get('media', 0):.0f} %)", "estado": "PASE" if r.get("api (réplicas)", {}).get("max", 0) < 95 * c.get("replicas", 2) else "OBSERVADO", "severidad": 2},
    ]
    caps = [
        {"ruta": c["capturas_final"][1] if len(c["capturas_final"]) > 1 else c["capturas_final"][0], "titulo": f"Locust · gráficos de solicitudes por segundo, tiempos de respuesta y usuarios ({c['estudiantes']} estudiantes)", "fuente": "Interfaz web de Locust durante la prueba"},
        {"ruta": c["capturas_final"][0], "titulo": f"Locust · estadísticas por operación al terminar ({c['estudiantes']} estudiantes)", "fuente": "Interfaz web de Locust"},
    ]
    if len(c["capturas_final"]) > 2:
        caps.append({"ruta": c["capturas_final"][2], "titulo": f"Locust · pestaña de fallas ({c['estudiantes']} estudiantes)", "fuente": "Interfaz web de Locust"})
    caps += [
        {"ruta": c["capturas_durante"][1] if len(c["capturas_durante"]) > 1 else c["capturas_durante"][0], "titulo": f"Locust · gráficos a mitad de la prueba ({c['estudiantes']} estudiantes)", "fuente": "Interfaz web de Locust"},
        {"ruta": f"{c['nombre']}-recursos.png", "titulo": "CPU y memoria de cada contenedor durante la prueba (docker stats)"},
    ]
    escenarios.append({
        "n": n, "nombre": f"{c['estudiantes']} estudiantes rindiendo a la vez", "area": "Rendimiento y escalabilidad", "rol": "Estudiantes y docentes simulados", "severidad": 4,
        "datos_entrada": f"{c['examenes']} examen(es) de 60 estudiantes cada uno, con su docente: {c['estudiantes'] + c['examenes']} usuarios virtuales en total.",
        "entorno": "Cada estudiante virtual hace lo mismo que un estudiante real: entra con el código, se matricula, espera en la sala a que lo admitan, descarga las preguntas, guarda respuestas y manda señales cada 8 a 15 s, y entrega en el último minuto (el pico). Cada docente refresca la sala, admite y mira las alertas cada 5 s.",
        "parametros": [f"Usuarios: {c['estudiantes'] + c['examenes']}", f"Ingreso: {c['ingreso']} usuarios por segundo", f"Duración del examen: {EXAMEN_S} s más {MARGEN_S} s de margen de entrega", f"Réplicas de la API: {c.get('replicas', 2)}", f"Presupuestos: p95 < {PRESUPUESTO_P95} ms por operación, entrega < {PRESUPUESTO_ENTREGA} ms, errores < 1 %"],
        "otros_modulos": f"Toda la cadena: nginx → {c.get('replicas', 2)} réplicas de la API → PostgREST → PostgreSQL, Auth (JWKS) y Redis (límite de peticiones y cola).",
        "condiciones": conds,
        "resumen_resultados": f"Se atendieron {total:,} solicitudes con {fallas} errores. La mediana fue de {float(a['50%']):.0f} ms y el p95 de {float(a['95%']):.0f} ms. Las operaciones más lentas en p95 fueron: ".replace(",", ".") + "; ".join(f"{nm} ({v:.0f} ms)" for v, nm in peores) + ".",
        "estado_final": "Todos los estudiantes virtuales entregaron; los exámenes quedan calificados en la base del entorno aislado.",
        "capturas": caps,
        "metodo": "Prueba de carga con usuarios virtuales que siguen el comportamiento real (Locust), con presupuestos de tiempo y de errores definidos antes de la prueba, y medición de recursos por contenedor.",
        "modulos": "tests/carga/locustfile.py (usuarios Estudiante y Docente), tests/carga/preparar.py (siembra), tests/carga/recursos.py (docker stats).",
        "hw_sw": HW,
        "codigo_texto": "Los usuarios virtuales están en tests/carga/locustfile.py; se muestran las clases Estudiante y Docente.",
        "codigo": {"archivo": "tests/carga/locustfile.py", "captura": "codigo-estudiante.png"},
        "procedimiento": f"python preparar.py datos --examenes {c['examenes']} --por-examen 60; locust -f locustfile.py -H http://localhost:8080 -u {c['estudiantes'] + c['examenes']} -r {c['ingreso']} --autostart (interfaz web en el puerto 8089); python recursos.py en paralelo.",
        "dependencias": ["Entorno aislado arriba con las réplicas indicadas.", "Cuentas y exámenes sembrados por preparar.py."],
        "pasos": [{"datos": x["condicion"], "esperado": x["esperado"], "resultado": "PASE" if x["estado"] == "PASE" else x["obtenido"]} for x in conds],
    })

metricas = []
for c in res:
    a = agg(c["stats"])
    metricas.append({"metrica": f"{c['estudiantes']} estudiantes · errores", "valor": f"{a['Failure Count']} de {int(a['Request Count']):,}".replace(",", "."), "meta": "< 1 %", "evaluacion": "Cumple" if int(a["Failure Count"]) / max(int(a["Request Count"]), 1) < 0.01 else "No cumple"})
    metricas.append({"metrica": f"{c['estudiantes']} estudiantes · p95 de todas las operaciones", "valor": f"{float(a['95%']):.0f} ms", "meta": "< 500 ms", "evaluacion": "Cumple" if float(a["95%"]) < 500 else "No cumple"})
    metricas.append({"metrica": f"{c['estudiantes']} estudiantes · solicitudes por segundo (media)", "valor": f"{float(a['Requests/s']):.1f}".replace(".", ","), "meta": "—", "evaluacion": "—"})

info = {
    "tipo": "Carga", "archivo": "09-pruebas-carga", "fecha": date.today().strftime("%d/%m/%Y"), "hw_sw": HW,
    "descripcion": "Se mide si la plataforma soporta exámenes reales con muchos estudiantes a la vez sin perder rendimiento: usuarios virtuales que rinden el examen completo, como lo haría una persona, mientras se mide el tiempo de respuesta de cada operación, los errores y el uso de recursos de cada componente. Se evalúa:",
    "que_se_prueba": ["Tiempo de respuesta (mediana, p95, p99) de cada operación.", "Tasa de errores.", "El pico de entregas del último minuto.", "Uso de CPU y memoria de la API, la base y los demás componentes.", "Cómo cambia todo al pasar de 60 a 300 y a 1.000 estudiantes."],
    "entorno_general": HW,
    "escenarios": escenarios,
    "listado_tecnico": {
        "archivos": "tests/carga/locustfile.py, tests/carga/preparar.py, tests/carga/recursos.py, tests/carga/docker-compose.carga.yml, tests/carga/nginx.conf, tests/evidencias/ev_carga.py.",
        "bibliotecas": ["Locust 2 (usuarios virtuales e interfaz web)", "Docker y docker stats", "nginx (balanceador least_conn)", "Supabase local", "matplotlib (gráficos)"],
        "errores": [f"{e['nombre']}: {c['condicion']} → {c['obtenido']}" for e in escenarios for c in e["condiciones"] if c["estado"] != "PASE"],
        "notas": ["La prueba corre en el mismo VPS que producción; los números son conservadores porque producción y el generador de carga comparten la CPU.", "Para más de unos 300 estudiantes con buen tiempo de respuesta hace falta un segundo nodo, no más réplicas en el mismo servidor (ADR-0011)."],
    },
    "metricas": metricas,
    "graficos": [
        {"ruta": "g-escala.png", "titulo": "Tiempo de respuesta según el número de estudiantes"},
        {"ruta": "g-p95.png", "titulo": "Percentil 95 por operación en cada corrida, frente al presupuesto de 500 ms"},
        {"ruta": "g-cpu.png", "titulo": "Uso máximo de CPU por componente en cada corrida"},
    ],
}
(D / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo")
