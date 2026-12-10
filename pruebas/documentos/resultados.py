"""Documento de Resultados y Discusión: métricas de las nueve pruebas frente a los objetivos SMART.

    uv run --no-project --with python-docx --with matplotlib python pruebas/documentos/resultados.py <carpeta ev> <salida.docx>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar import Doc  # noqa: E402

EV = Path(sys.argv[1])
SALIDA = Path(sys.argv[2])
TIPOS = [("unitarias", "Unitarias"), ("caja-negra", "Caja negra"), ("e2e", "E2E"), ("integracion", "Integración"), ("humo", "Humo"), ("funcional", "Funcionales"), ("caja-blanca", "Caja blanca"), ("agentes", "Agentes de IA"), ("carga", "Carga")]
info = {k: json.loads((EV / k / "escenarios.json").read_text(encoding="utf-8")) for k, _ in TIPOS if (EV / k / "escenarios.json").exists()}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def condiciones(k: str) -> list[dict[str, Any]]:
    return [c for e in info.get(k, {}).get("escenarios", []) for c in e["condiciones"]]


def metrica(k: str, texto: str) -> dict[str, str] | None:
    return next((m for m in info.get(k, {}).get("metricas", []) if texto.lower() in m["metrica"].lower()), None)


def obtenido(k: str, texto: str) -> str:
    c = next((c for c in condiciones(k) if texto.lower() in c["condicion"].lower()), None)
    return c["obtenido"] if c else "—"


# --- tabla y gráfico de resultados por tipo
filas, nombres, pases, obs = [], [], [], []
for k, n in TIPOS:
    cs = condiciones(k)
    if not cs:
        continue
    p = sum(c["estado"] == "PASE" for c in cs)
    filas.append([n, len(info[k]["escenarios"]), len(cs), p, len(cs) - p, f"{100 * p / len(cs):.0f} %", sum(len(e["capturas"]) + (1 if e.get("codigo") else 0) for e in info[k]["escenarios"])])
    nombres.append(n)
    pases.append(p)
    obs.append(len(cs) - p)
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.barh(nombres, pases, color="#2f7d3a", label="PASE")
ax.barh(nombres, obs, left=pases, color="#c0392b", label="OBSERVADO")
for i, (a, b) in enumerate(zip(pases, obs, strict=True)):
    ax.text(a + b + 0.5, i, f"{100 * a / (a + b):.0f} %", va="center", fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("condiciones evaluadas")
ax.set_title("Resultado de las condiciones de prueba por tipo")
ax.legend(loc="lower right")
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
g1 = EV / "g-resumen.png"
fig.savefig(g1, dpi=160)
plt.close(fig)

# --- objetivos SMART con tiempo
alerta = obtenido("integracion", "pantalla del docente")
voz = obtenido("integracion", "Tiempo desde la señal")
try:
    v_alerta = float(alerta.split(" en ")[-1].replace(" s", "").replace(",", "."))
except ValueError:
    v_alerta = float("nan")
try:
    v_voz = float(voz.replace(" s", "").replace(",", "."))
except ValueError:
    v_voz = float("nan")
fig, ax = plt.subplots(figsize=(8, 3.4))
etiquetas = ["Alerta de navegador/cámara\nal docente", "Alerta de IA por voz\n(análisis guardado)"]
medidos, metas = [v_alerta, v_voz], [5, 10]
ax.barh(etiquetas, metas, color="#e5e7eb", label="meta (máximo)")
ax.barh(etiquetas, medidos, height=0.45, color=["#2f7d3a" if m < t else "#c0392b" for m, t in zip(medidos, metas, strict=True)], label="medido")
for i, m in enumerate(medidos):
    ax.text(m + 0.2, i, f"{m:.2f} s".replace(".", ","), va="center")
ax.set_xlabel("segundos")
ax.set_title("Objetivos SMART de latencia: medido frente a la meta")
ax.legend(loc="lower right", fontsize=8.5)
fig.tight_layout()
g2 = EV / "g-smart.png"
fig.savefig(g2, dpi=160)
plt.close(fig)

carga = info.get("carga", {})
carga_filas = [[m["metrica"], m["valor"], m["meta"], m["evaluacion"]] for m in carga.get("metricas", [])]

d = Doc()
d.h("Resultados", 1)
d.h("Introducción", 2)
d.p(
    "Este capítulo presenta los resultados de las nueve pruebas aplicadas al Sistema Proctoring y los contrasta con los objetivos del proyecto y con otros trabajos. "
    "Todas las cifras provienen de ejecuciones reales registradas entre el 27/11/2026 y el 02/12/2026: las pruebas que escriben datos corrieron en un entorno aislado "
    "con la misma imagen de producción y las de humo, en producción y en modo de solo lectura. Cada prueba tiene su documento (escenario, código, ejecución y capturas) "
    "y su matriz en Excel, que se adjuntan como anexos.",
    0,
)
d.h("Presentación de resultados", 2)
d.tabla("Resultados por tipo de prueba", ["Tipo de prueba", "Escenarios", "Condiciones", "PASE", "OBSERVADO", "% PASE", "Evidencias"], filas, [3.4, 1.8, 2.0, 1.4, 2.0, 1.6, 2.0])
d.figura(g1, "Condiciones que pasan y que quedan observadas en cada tipo de prueba")
d.p(
    "Las condiciones observadas no son fallas de ejecución de las pruebas: son defectos reales del sistema que las pruebas encontraron y que quedan documentados con su causa, "
    "su responsable y la corrección propuesta. Una prueba que nunca falla no demuestra nada; estas fallas son el resultado útil de la validación.",
    0,
)
d.h("Métricas de calidad del software", 3)
calidad = [
    ["Pruebas unitarias que pasan", (metrica("unitarias", "pasan") or {}).get("valor", "—"), "Todas", (metrica("unitarias", "pasan") or {}).get("evaluacion", "—")],
    ["Cobertura del dominio de la API", (metrica("unitarias", "cobertura") or {}).get("valor", "—"), "≥ 80 %", (metrica("unitarias", "cobertura") or {}).get("evaluacion", "—")],
    ["Puntaje de mutación del dominio", (metrica("caja-blanca", "mutación") or {}).get("valor", "—"), "≥ 90 %", (metrica("caja-blanca", "mutación") or {}).get("evaluacion", "—")],
    ["Complejidad ciclomática media del backend", (metrica("caja-blanca", "complejidad") or {}).get("valor", "—"), "rango A", (metrica("caja-blanca", "complejidad") or {}).get("evaluacion", "—")],
    ["Comprobaciones de humo en producción", (metrica("humo", "pasan") or {}).get("valor", "—"), "Todas", (metrica("humo", "pasan") or {}).get("evaluacion", "—")],
    ["Intentos de trampa y ataque resistidos", (metrica("agentes", "resistió") or {}).get("valor", "—"), "100 %", (metrica("agentes", "resistió") or {}).get("evaluacion", "—")],
]
d.tabla("Métricas de calidad del software", ["Métrica", "Valor", "Meta", "Evaluación"], calidad, [6.0, 4.2, 2.6, 2.6])
d.h("Métricas de rendimiento (carga)", 3)
if carga_filas:
    d.tabla("Resultados de las pruebas de carga", ["Métrica", "Valor", "Meta", "Evaluación"], carga_filas, [6.5, 3.8, 2.6, 2.6])
for gname, titulo in (("g-escala.png", "Tiempo de respuesta según el número de estudiantes (Locust)"), ("g-p95.png", "Percentil 95 por operación en cada corrida de carga")):
    if (EV / "carga" / gname).exists():
        d.figura(EV / "carga" / gname, titulo)

d.h("Discusión de resultados", 1)
d.p("Se discute cada objetivo medible del proyecto: el valor obtenido, si se alinea o contradice la meta, y con qué se compara.", 0)
smart = [
    ["OE1 · Detección en 4 tipos (identidad, foco, mirada, IA por voz) con accuracy ≥ 80 % y FPR < 20 % por módulo", "No medido con datos etiquetados. Las pruebas verifican que cada detector emite su señal con la severidad correcta (100 % en caja negra), pero no su exactitud frente a casos reales.", "≥ 80 % / < 20 %", "Pendiente"],
    ["OE2 · Alerta de navegador o cámara al docente en < 5 s", f"{alerta} (integración, pantalla del docente); p95 de 3,1 s con 300 estudiantes (carga del 18/11/2026)", "< 5 s", "Cumple" if v_alerta < 5 else "No cumple"],
    ["OE3 · Alerta de IA por voz en < 10 s", f"{voz} desde la señal hasta el análisis guardado, con el entorno sin carga", "< 10 s", "Cumple" if v_voz < 10 else "No cumple"],
    ["OE4 · Verificación facial P90 < 500 ms", "No medido en estas baterías: la cámara simulada no tiene rostro y el motor facial solo se probó en unitarias.", "< 500 ms", "Pendiente"],
    ["OE5 · Despliegue con CI/CD hasta la semana 15", "CI completo en GitHub Actions (lint, tipos, pruebas, arquitectura, imágenes, carga). El despliegue a producción es por script sobre la API de Dokploy, no automático al hacer merge.", "CI/CD", "Parcial"],
]
d.tabla("Objetivos SMART: resultado obtenido y evaluación", ["Objetivo", "Resultado obtenido", "Meta", "Evaluación"], smart, [4.6, 6.6, 2.0, 2.2])
d.figura(g2, "Objetivos de latencia medidos frente a su meta")
d.h("Alineación y contradicción con los objetivos", 2)
for parrafo in [
    f"OE2 se alinea con la meta con amplio margen: la alerta aparece en la pantalla del docente en {alerta.split(' en ')[-1] if ' en ' in alerta else alerta}. Esto lo hace Supabase Realtime, que empuja la fila nueva de la tabla alerts por WebSocket sin que la web tenga que consultar. Con 300 estudiantes el percentil 95 subió a 3,1 s y siguió dentro de la meta; el límite observado no es la latencia, sino las aproximadamente 200 conexiones simultáneas del plan gratuito de Realtime.",
    f"OE3 contradice la meta: el análisis de voz tarda {voz}, por encima de los 10 s. El tiempo se va en transcribir con Whisper small en CPU (unos 10 s por un fragmento de 5 s con 2 vCPU por worker). La similitud semántica sí funciona (0,82 con un enunciado transcrito con errores, sobre un umbral de 0,60). Para cumplir hace falta reducir el tiempo de transcripción (modelo más pequeño solo para el primer filtro, más núcleos por worker o una GPU), lo que se deja como recomendación para el servicio de IA.",
    "OE1 y OE4 no se pueden dar por cumplidos ni por incumplidos: medir accuracy y FPR exige grabaciones reales y etiquetadas (personas que miran fuera, se ausentan, hablan o consultan un asistente), y medir el P90 de la verificación facial exige rostros reales. Las baterías de este informe demuestran que los detectores están integrados y que sus señales llegan con la severidad correcta, pero no su exactitud. Se propone un protocolo de grabación con voluntarios para cerrar estos dos objetivos.",
    "OE5 se cumple a medias: la integración continua está completa y bloquea cualquier PR que rompa una prueba o la arquitectura, pero el despliegue continuo no es automático. La causa es una decisión de seguridad: el panel de Dokploy no está expuesto a internet y su webhook no es alcanzable desde GitHub.",
    "En calidad del software, los resultados se alinean con lo esperado para un sistema que se apoya en pruebas automáticas: miles de pruebas unitarias sin fallas, cobertura alta en el dominio y un puntaje de mutación por encima del 90 %, que indica que las pruebas detectan cambios reales del código y no solo lo recorren.",
    "Las pruebas que más aportaron fueron las que cruzan fronteras: integración y agentes de IA encontraron que varias políticas RLS dejan hacer por PostgREST lo que la API controla (insertar eventos, matricularse sin código, responder sin ser admitido, cambiar respuestas, leer la corrección, y en el caso crítico, crear un examen propio siendo estudiante). Es una contradicción con el principio de diseño del ADR-0010 (la autorización vive en la API), y su corrección es una migración que restrinja esas políticas.",
]:
    d.p(parrafo, 0)
d.h("Comparación con otros trabajos y estándares", 2)
comparacion = [
    ["Tiempo de respuesta percibido", "Nielsen (1993): 1 s mantiene el flujo; 10 s es el límite de la atención", f"Alerta al docente en {alerta.split(' en ')[-1] if ' en ' in alerta else alerta}; análisis de voz en {voz}", "La alerta está por debajo de 1 s; el análisis de voz supera los 10 s"],
    ["Carga de la web", "web.dev: LCP ≤ 2,5 s es «bueno»", "Humo: la web responde en menos de 1 s por petición; la carga completa en frío con 250 visitantes tuvo p95 de 11,8 s (18/11/2026)", "Cumple en uso normal; no bajo una avalancha de visitantes sin caché"],
    ["Supervisión con hardware", "Atoum et al. (2017): cámara frontal, cámara vestible y micrófono, 24 sujetos", "Solo la cámara del equipo y el micrófono; detección en el cliente", "Menor costo de adopción; falta medir la exactitud con datos propios"],
    ["Decisión humana", "Atoum et al. (2017) clasifica automáticamente el comportamiento como trampa", "El sistema calcula un riesgo desglosado por señal y nunca decide: la decisión es del docente con justificación", "Alineado con un enfoque de auditor y no de juez"],
]
d.tabla("Comparación de los resultados con otros trabajos y estándares", ["Aspecto", "Referencia", "Este proyecto", "Lectura"], comparacion, [3.0, 4.5, 4.5, 3.4])
d.h("Conclusiones", 1)
for t in [
    "El flujo completo del examen (crear, ingresar, admitir, rendir, supervisar, entregar, calificar y decidir) funciona de extremo a extremo en la web y en la app de escritorio, y la alerta en vivo al docente cumple su meta con amplio margen.",
    "La plataforma sostiene un examen de 60 estudiantes sin errores y por debajo de los presupuestos de tiempo; a partir de unos 300 estudiantes simultáneos un solo servidor se acerca a su límite y hace falta escalar con un segundo nodo.",
    "El objetivo de la alerta de IA por voz no se cumple todavía (más de 10 s), y la exactitud de los detectores no está medida: son las dos deudas principales frente a los objetivos SMART.",
    "Las pruebas encontraron defectos reales y priorizados; el más grave (AS-H01) y la mayoría de los altos comparten una causa corregible con una sola migración de políticas RLS.",
]:
    d.vinetas([t])
d.h("Recomendaciones", 1)
d.vinetas([
    "Migración de RLS que elimine la escritura directa de estudiantes en events, answers y session_participants, y que exija el rol teacher en exam_sessions (responsable: Jesús; revisión: Héctor).",
    "Contar el límite de peticiones después de verificar la firma del token (Héctor).",
    "Aplicar la aleatorización y el pool también a las preguntas propias (Héctor).",
    "Reducir la latencia del análisis de voz por debajo de 10 s (Pierreluiggi).",
    "Medir accuracy, FPR y P90 de la verificación facial con un protocolo de grabación con voluntarios (Jesús y Pierreluiggi).",
    "Corregir la coma decimal, el enlace directo a la sala, el contador del editor y la calificación de desarrollos (Rider).",
])
d.h("Referencias", 1)
for r in [
    "Atoum, Y., Chen, L., Liu, A. X., Hsu, S. D. H., & Liu, X. (2017). Automated online exam proctoring. IEEE Transactions on Multimedia, 19(7), 1609–1624. https://doi.org/10.1109/TMM.2017.2656064",
    "Google. (s. f.). Largest Contentful Paint (LCP). web.dev. https://web.dev/articles/lcp",
    "McCabe, T. J. (1976). A complexity measure. IEEE Transactions on Software Engineering, SE-2(4), 308–320. https://doi.org/10.1109/TSE.1976.233837",
    "Miller, R. B. (1968). Response time in man-computer conversational transactions. Proceedings of the AFIPS Fall Joint Computer Conference, 33, 267–277.",
    "Nielsen, J. (1993). Usability engineering. Academic Press.",
    "Nielsen Norman Group. (1993/2014). Response times: The 3 important limits. https://www.nngroup.com/articles/response-times-3-important-limits/",
]:
    q = d.d.add_paragraph(r)
    q.paragraph_format.left_indent = d.d.styles["Normal"].paragraph_format.left_indent
    from docx.shared import Cm

    q.paragraph_format.first_line_indent = Cm(-1.27)
    q.paragraph_format.left_indent = Cm(1.27)
d.guardar(SALIDA)
print(SALIDA)
