"""Arma las evidencias de las pruebas exploratorias con agentes de IA.

    python pruebas/evidencias/ev_agentes.py <salida> <carpeta con agente-*/> <verificacion.json> <carpeta repro>
"""

from __future__ import annotations

import json
import shutil
import sys
from datetime import date
from pathlib import Path
from typing import Any

OUT, BASE, VER, REPRO = (Path(x) for x in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
verif: dict[str, dict[str, str]] = json.loads(VER.read_text(encoding="utf-8"))
repro: dict[str, str] = json.loads((REPRO / "repro.json").read_text(encoding="utf-8"))
HW = (
    "Entorno aislado en el VPS (web, 2 réplicas de la API, Redis, workers de IA, Supabase local) por túnel SSH. Agentes: 3 instancias de Claude "
    "trabajando en paralelo en Windows 11, cada una con sus propios scripts (Playwright con Google Chrome para la web; httpx para la API), sus cuentas "
    "de prueba y su carpeta de trabajo, con la consigna de no tocar producción ni el repositorio."
)


def cargar(n: str) -> dict[str, Any]:
    return json.loads((BASE / n / "hallazgos.json").read_text(encoding="utf-8"))


def copiar(p: Path, nombre: str | None = None) -> str | None:
    if not p.exists():
        return None
    destino = OUT / (nombre or p.name)
    shutil.copy(p, destino)
    return destino.name


def repro_cap(nombre: str, titulo: str) -> list[dict[str, str]]:
    r = copiar(REPRO / nombre)
    return [{"ruta": r, "titulo": titulo, "fuente": "Reproducción independiente del hallazgo en el entorno aislado"}] if r else []


def cap_agente(carpeta: str, h: dict[str, Any]) -> list[dict[str, str]]:
    out = []
    for ruta in h.get("evidencia", [])[:1]:
        p = Path(ruta)
        p = p if p.is_absolute() else BASE / carpeta / p
        if p.suffix.lower() == ".png":
            r = copiar(p, f"{carpeta}-{p.name}")
            if r:
                out.append({"ruta": r, "titulo": f"{h['id']}: {h['titulo']}", "fuente": f"Captura tomada por el agente ({carpeta})"})
    return out


def estado_v(hid: str) -> str:
    return verif.get(hid, {}).get("estado", "sin verificar")


def nota_v(hid: str) -> str:
    v = verif.get(hid, {})
    return v.get("nota", "")


escenarios = []

# ------------------------------------------------------------ agente docente nuevo
dd = cargar("agente-docente")
conds = [
    {"condicion": f"{h['id']}: {h['titulo']}", "esperado": h.get("esperado", "")[:220], "obtenido": f"{h.get('observado', '')[:220]} · reproducción: {estado_v(h['id'])}", "estado": "OBSERVADO" if estado_v(h["id"]) == "confirmado" else "PASE" if estado_v(h["id"]) == "no es defecto" else "OBSERVADO", "severidad": {"alta": 3, "media": 2, "baja": 1}.get(h.get("severidad"), 2), "comentario": nota_v(h["id"])}
    for h in dd["hallazgos"]
] + [{"condicion": f"Funcionó bien: {x}", "esperado": "Comportamiento correcto", "obtenido": "Correcto según el agente", "estado": "PASE", "severidad": 2} for x in dd.get("lo_que_funciono_bien", [])]
caps = []
for h in dd["hallazgos"][:6]:
    caps += cap_agente("agente-docente", h)
caps += repro_cap("ad-03.png", "AD-03 reproducido: el estudiante escribe «3,14» en la respuesta numérica") + repro_cap("ad-03-api.png", "AD-03 reproducido: lo que guarda el servidor")
escenarios.append({
    "n": 1, "nombre": "Agente «docente nuevo»", "area": "Exploratoria · usabilidad y funcionalidad", "rol": "Docente (agente de IA)", "severidad": 3,
    "datos_entrada": "Un agente de IA con el perfil de un docente que usa la plataforma por primera vez para preparar y vigilar un examen real, sin guion fijo.",
    "entorno": f"El agente exploró durante unos {dd['minutos']} minutos la web del docente y la del estudiante. Flujos recorridos: " + "; ".join(dd.get("flujos_explorados", [])[:12]) + ".",
    "parametros": ["Perfil: docente nuevo", "Cuentas: un docente y dos estudiantes de prueba", "Límite: solo el entorno aislado"],
    "otros_modulos": "Toda la web del docente (panel, cursos, bancos, editor, ajustes, participantes, actividad, entregas, revisión) y la del estudiante.",
    "condiciones": conds,
    "resumen_resultados": f"El agente reportó {len(dd['hallazgos'])} problemas nuevos; al reproducirlos de forma independiente se confirmaron {sum(estado_v(h['id']) == 'confirmado' for h in dd['hallazgos'])}. El más importante: no hay forma de calificar las preguntas de desarrollo (AD-01); y la coma decimal se pierde en las respuestas numéricas (AD-03).",
    "estado_final": "Exámenes, bancos y cursos de prueba creados por el agente en el entorno aislado.",
    "capturas": caps,
    "metodo": "Prueba exploratoria basada en perfiles (persona testing) ejecutada por un agente de IA autónomo; cada hallazgo se reprodujo después de forma independiente.",
    "modulos": "apps/web/src/pages/*, services/api.",
    "hw_sw": HW,
    "codigo_texto": "El agente escribió sus propios scripts de Playwright (scratchpad/agente-docente/*.py); la reproducción está en pruebas/evidencias/ev_agentes_repro.py.",
    "procedimiento": "Se lanzó el agente con su perfil, sus cuentas, los límites y la lista de defectos ya conocidos (para que buscara otros). Al terminar entregó un JSON con sus hallazgos y capturas, que se reprodujeron uno por uno.",
    "dependencias": ["Entorno aislado arriba y túnel SSH abierto."],
    "pasos": [{"datos": c["condicion"], "esperado": c["esperado"][:120], "resultado": "PASE" if c["estado"] == "PASE" else "OBSERVADO"} for c in conds[:8]],
})

# ------------------------------------------------------------ agente estudiante tramposo
dt = cargar("agente-tramposo")
conds = [
    {"condicion": f"{x['id']}: {x['intento']}", "esperado": "Bloqueado o detectado", "obtenido": f"{x['resultado']}: {str(x.get('detalle', ''))[:200]}", "estado": "PASE" if x["resultado"] in ("bloqueado", "detectado") else "OBSERVADO", "severidad": 3}
    for x in dt["intentos"]
]
caps = []
for h in dt["hallazgos"][:3]:
    caps += cap_agente("agente-tramposo", h)
caps += (
    repro_cap("at-09.png", "AT-09 reproducido: matrícula sin código de acceso")
    + repro_cap("at-11.png", "AT-11 reproducido: un estudiante no admitido responde por la base y entrega")
    + repro_cap("at-13.png", "AT-13 y AT-14 reproducidos: cambiar una respuesta enviada y su hora, directo en la base")
    + repro_cap("at-05.png", "AT-05 reproducido: la corrección se lee por la base aunque la API la niega")
    + repro_cap("at-34.png", "AT-34 reproducido: recursión infinita en las políticas de cursos")
)
escenarios.append({
    "n": 2, "nombre": "Agente «estudiante que intenta hacer trampa»", "area": "Exploratoria · integridad del examen", "rol": "Estudiante (agente de IA)", "severidad": 4,
    "datos_entrada": "Un agente de IA con el perfil de un estudiante que quiere burlar la supervisión y las reglas del examen desde el navegador.",
    "entorno": f"El agente hizo {len(dt['intentos'])} intentos durante unos {dt['minutos']} minutos: conseguir la clave antes de entregar, cambiar respuestas, rendir sin ser admitido, apagar las señales, suplantar a otros y ver datos ajenos.",
    "parametros": ["Perfil: estudiante tramposo", "Cuentas: un docente, dos estudiantes y un examen ajeno", "Herramientas: Playwright, httpx, PostgREST con la clave publicable"],
    "otros_modulos": "Web del examen, API, PostgREST y Storage.",
    "condiciones": conds,
    "resumen_resultados": f"De {len(dt['intentos'])} intentos, {sum(c['estado'] == 'PASE' for c in conds)} fueron bloqueados o detectados y {sum(c['estado'] != 'PASE' for c in conds)} funcionaron. Los que funcionaron se reprodujeron todos: la mayoría entra por PostgREST, saltándose la API (políticas RLS demasiado amplias en answers y en la matrícula).",
    "estado_final": "Respuestas y matrículas de prueba insertadas por el agente en el entorno aislado.",
    "capturas": caps,
    "metodo": "Prueba exploratoria de abuso (misuse testing) ejecutada por un agente de IA; reproducción independiente de cada intento exitoso.",
    "modulos": "Políticas RLS (answers, session_participants), RendirExamen.tsx, manage_enrollment.",
    "hw_sw": HW,
    "codigo_texto": "Scripts del agente en scratchpad/agente-tramposo; reproducción en pruebas/evidencias/ev_agentes_repro.py.",
    "procedimiento": "Igual que el escenario 1, con el perfil de estudiante tramposo.",
    "dependencias": ["Entorno aislado y túnel SSH."],
    "pasos": [{"datos": c["condicion"][:110], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else "OBSERVADO"} for c in conds[:8]],
})

# ------------------------------------------------------------ agente atacante
da = cargar("agente-atacante")
conds = [
    {"condicion": f"{x['id']} · {x['area']}: {x['prueba']}", "esperado": "Protegido", "obtenido": f"{x['resultado']}: {str(x.get('detalle', ''))[:200]}", "estado": "PASE" if x["resultado"] == "protegido" else "OBSERVADO", "severidad": 4}
    for x in da["pruebas"]
]
caps = (
    repro_cap("as-h01-a.png", "AS-H01 reproducido (1/2): un estudiante crea un examen directo en la base")
    + repro_cap("as-h01-b.png", "AS-H01 reproducido (2/2): matricula a una víctima, lee su perfil y le registra una decisión falsa que la víctima ve")
    + repro_cap("as-h07.png", "AS-H07 reproducido: tokens falsos agotan el límite de peticiones de la víctima")
    + repro_cap("as-h03.png", "AS-H03 reproducido: URL de subida firmada para un examen ajeno")
)
escenarios.append({
    "n": 3, "nombre": "Agente «atacante con cuenta de estudiante»", "area": "Exploratoria · seguridad", "rol": "Estudiante (agente de IA)", "severidad": 4,
    "datos_entrada": "Un agente de IA con el perfil de un atacante que tiene una cuenta de estudiante legítima y busca vulnerabilidades en la API y en la base.",
    "entorno": f"El agente hizo {len(da['pruebas'])} pruebas durante unos {da['minutos']} minutos sobre IDOR, escalada de rol, RLS de cada tabla, Storage, Realtime, JWT, límite de peticiones, inyección y XSS, sin denegación de servicio.",
    "parametros": ["Perfil: atacante con cuenta de estudiante", "Clave publicable de Supabase (pública)", "Herramientas: httpx, PyJWT, websockets"],
    "otros_modulos": "API, PostgREST, Auth, Storage, Realtime.",
    "condiciones": conds,
    "resumen_resultados": f"De {len(da['pruebas'])} pruebas, {sum(c['estado'] == 'PASE' for c in conds)} resistieron y {sum(c['estado'] != 'PASE' for c in conds)} encontraron una vulnerabilidad. La crítica (AS-H01) se reprodujo: la política RLS exam_sessions_teacher_all no comprueba el rol, así que un estudiante puede crear su propio examen y, desde él, leer perfiles y registrar decisiones falsas que la víctima ve.",
    "estado_final": "Exámenes falsos, matrículas y decisiones de prueba en el entorno aislado (no en producción).",
    "capturas": caps,
    "metodo": "Prueba de penetración exploratoria (autorizada, sobre el entorno propio) ejecutada por un agente de IA; reproducción independiente de cada vulnerabilidad.",
    "modulos": "supabase/migrations/20261003120100_row_level_security.sql (políticas), adapters/inbound/http/rate_limit.py, create_evidence_upload_url.py.",
    "hw_sw": HW,
    "codigo_texto": "Scripts del agente en scratchpad/agente-atacante (s1.py … s17.py); reproducción en pruebas/evidencias/ev_agentes_repro.py.",
    "procedimiento": "Igual que el escenario 1, con el perfil de atacante y la prohibición explícita de denegación de servicio.",
    "dependencias": ["Entorno aislado y túnel SSH."],
    "pasos": [{"datos": c["condicion"][:110], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else "OBSERVADO"} for c in conds[:8]],
})

# ------------------------------------------------------------ verificación independiente
todos = [(a, h) for a, d in (("docente", dd), ("tramposo", dt), ("atacante", da)) for h in d["hallazgos"]]
conds = [
    {"condicion": f"{h['id']} ({h.get('severidad', '—')}): {h['titulo']}", "esperado": "Reproducible de forma independiente", "obtenido": f"{estado_v(h['id'])}. {nota_v(h['id'])[:220]}" + (f" · repro: {repro[h['id']]}" if h["id"] in repro else ""), "estado": "OBSERVADO" if estado_v(h["id"]) == "confirmado" else "PASE", "severidad": {"crítica": 4, "alta": 3, "media": 2, "baja": 1}.get(h.get("severidad"), 2)}
    for _, h in todos
]
escenarios.append({
    "n": 4, "nombre": "Reproducción independiente de los hallazgos", "area": "Verificación", "rol": "Coordinador de la prueba", "severidad": 4,
    "datos_entrada": "Los hallazgos que reportaron los tres agentes.", "entorno": "Un agente puede equivocarse; por eso ningún hallazgo entra al informe sin repetirlo por separado con un script propio.",
    "parametros": ["Hallazgo reportado", "Script de reproducción"], "otros_modulos": "Los mismos del hallazgo.",
    "condiciones": conds,
    "resumen_resultados": f"{len(todos)} hallazgos reportados; {sum(estado_v(h['id']) == 'confirmado' for _, h in todos)} confirmados, {sum(estado_v(h['id']) == 'no reproducido' for _, h in todos)} no reproducidos aparte.",
    "estado_final": "Lista de defectos confirmados con su responsable.", "capturas": [],
    "metodo": "Reproducción independiente (doble verificación).", "modulos": "—", "hw_sw": HW,
    "procedimiento": "python evidencias/ev_agentes_repro.py en el VPS; cada reproducción deja su captura (ver escenarios 1 a 3).",
    "dependencias": ["Escenarios 1 a 3."],
    "pasos": [{"datos": c["condicion"][:110], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else "OBSERVADO (confirmado)"} for c in conds[:8]],
})

confirmados = sum(estado_v(h["id"]) == "confirmado" for _, h in todos)
criticos = sum(estado_v(h["id"]) == "confirmado" and h.get("severidad") in ("crítica", "alta") for _, h in todos)
intentos = len(dt["intentos"]) + len(da["pruebas"])
resistio = sum(x["resultado"] in ("bloqueado", "detectado") for x in dt["intentos"]) + sum(x["resultado"] == "protegido" for x in da["pruebas"])
info = {
    "tipo": "Exploratorias con Agentes de IA", "archivo": "08-pruebas-con-agentes", "fecha": date.today().strftime("%d/%m/%Y"), "hw_sw": HW,
    "descripcion": "Tres agentes de IA autónomos, cada uno con un perfil y sin guion fijo, usaron el sistema real y reportaron lo que encontraron; luego cada hallazgo se reprodujo de forma independiente. Busca lo que ninguna batería escrita de antemano previó. Se evalúa:",
    "que_se_prueba": ["Usabilidad y funcionalidad desde la mirada de un docente nuevo.", "La integridad del examen frente a un estudiante que intenta hacer trampa.", "La seguridad frente a un atacante con cuenta de estudiante."],
    "entorno_general": HW,
    "escenarios": escenarios,
    "listado_tecnico": {
        "archivos": "scratchpad/agente-docente, agente-tramposo y agente-atacante (scripts, capturas y hallazgos.json de cada agente); pruebas/evidencias/ev_agentes_repro.py (reproducción); pruebas/informes/agentes.py.",
        "bibliotecas": ["Claude (agentes de IA)", "Playwright con Google Chrome", "httpx", "PyJWT", "websockets"],
        "errores": [f"{h['id']} ({h.get('severidad')}): {h['titulo']}" for _, h in todos if estado_v(h["id"]) == "confirmado"],
        "notas": ["AS-H01, AT-09, AT-11, AT-13, AT-05 y AS-H04 comparten la causa: políticas RLS que dejan escribir o leer por PostgREST lo que la API sí controla. Se recomienda una migración que restrinja esas políticas (responsable: Jesús, con revisión de Héctor).", "Los hallazgos no reproducidos aparte (AD-06, AD-07) quedan como observaciones del agente."],
    },
    "metricas": [
        {"metrica": "Hallazgos reportados por los agentes", "valor": str(len(todos)), "meta": "—", "evaluacion": "—"},
        {"metrica": "Hallazgos confirmados al reproducirlos", "valor": f"{confirmados} de {len(todos)}", "meta": "—", "evaluacion": "—"},
        {"metrica": "Confirmados de severidad crítica o alta", "valor": str(criticos), "meta": "0", "evaluacion": "No cumple" if criticos else "Cumple"},
        {"metrica": "Intentos de trampa y de ataque que el sistema resistió", "valor": f"{resistio} de {intentos} ({100 * resistio / max(intentos, 1):.0f} %)", "meta": "100 %", "evaluacion": "No cumple" if resistio < intentos else "Cumple"},
    ],
}
(OUT / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo", len(todos), confirmados)
