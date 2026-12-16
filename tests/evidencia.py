"""Corre una batería de pruebas y deja cada corrida, con sus logs, junto al código de la prueba.

Uso (desde la raíz del repo):

    python tests/evidencia.py --list            # qué baterías hay y qué necesita cada una
    python tests/evidencia.py UNIT-API          # una
    python tests/evidencia.py UNIT-API UNIT-WEB # varias
    python tests/evidencia.py --locales         # todas las que no necesitan el entorno aislado
    python tests/evidencia.py SECURITY --corridas 3   # tres corridas seguidas

Cada corrida es una carpeta nueva; las anteriores **no se borran** (pedido del docente,
13/12: «por cada prueba tiene que estar la ejecución, los logs», y varias corridas):

    tests/<tipo>/corridas/<ID>/
        README.md      resumen de todas las corridas: válidas, inválidas con su motivo, consolidado
        corrida-01/
        corrida-02/ …
        output.txt     salida completa de la herramienta (pytest, vitest, locust…)
        junit.xml      resultados caso a caso en JUnit XML (lo leen CI y el resumen)
        results.json   casos con su ID, técnica y descripción (baterías de tests/)
        run.json       qué se corrió: comando, commit, fecha, duración, código de salida
        summary.md     el resumen legible: totales, fallas y de dónde sale cada dato
        (locust)       report.html, stats.csv, stats_history.csv, failures.csv, resources.csv

Nada en `summary.md` se escribe a mano: se arma con `junit.xml`, `results.json` y
`run.json`. Si la prueba falla, la evidencia se guarda igual y el script devuelve 1.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
#: El índice general (apunta a las corridas de cada prueba, que viven en tests/).
DESTINO = RAIZ / "docs" / "evidence"

#: Dónde vive cada prueba (y por lo tanto sus corridas). Las unitarias están en la suite de cada
#: servicio; su evidencia va en tests/unitarias para que todas las pruebas se lean en un solo sitio.
CARPETA: dict[str, str] = {
    **{i: "tests/unitarias" for i in ("UNIT-API", "UNIT-AI", "UNIT-WEB", "UNIT-DESKTOP", "UNIT-AUTOSCALER")},
    "WHITE-BOX": "tests/caja_blanca",
    "BLACK-BOX": "tests/caja_negra",
    "BLACK-BOX-WEB": "tests/caja_negra",
    "FUNCTIONAL": "tests/funcional",
    "INTEGRATION": "tests/integracion",
    "SECURITY": "tests/seguridad",
    "E2E-WEB": "tests/e2e",
    "SMOKE-PROD": "tests/humo",
    **{i: "tests/carga" for i in ("STRESS-STEPS", "BREAKPOINT", "AVAILABILITY", "LOAD", "LOAD-FULL", "K6-STRESS",
                                   "K6-EDGE", "REALTIME", "BROWSERS")},
    "AI-VOICE-QUEUE": "tests/ia",
    "AI-MODELS": "tests/ia",
    "LIGHTHOUSE": "tests/web",
    "CODE-QUALITY": "tests/calidad",
    "EXPLORATORY-AGENTS": "tests/exploratorias",
    **{i: "tests/eficacia" for i in ("EFFICACY-IDENTITY", "EFFICACY-DESKTOP", "EFFICACY-GAZE", "EFFICACY-AI-VOICE")},
}


def dir_bateria(ident: str) -> Path:
    return RAIZ / CARPETA[ident] / "corridas" / ident


def corridas(ident: str) -> list[Path]:
    d = dir_bateria(ident)
    return sorted(p for p in d.glob("corrida-*") if p.is_dir()) if d.exists() else []


def nueva_corrida(ident: str) -> Path:
    hechas = [int(p.name.split("-")[1]) for p in corridas(ident)]
    carpeta = dir_bateria(ident) / f"corrida-{(max(hechas) + 1 if hechas else 1):02d}"
    carpeta.mkdir(parents=True)
    return carpeta


def validez(corrida: Path) -> tuple[bool, str]:
    """¿La corrida cuenta? Una prueba que encuentra fallos es una corrida **válida** (su resultado es
    ese); es inválida la que no llegó a medir: el entorno no estaba, se interrumpió o no corrió ningún
    caso. Un `invalida.txt` en la carpeta la marca a mano, con el motivo dentro."""
    marca = corrida / "invalida.txt"
    if marca.exists():
        return False, marca.read_text(encoding="utf-8").strip()
    rj = corrida / "run.json"
    if not rj.exists():
        return False, "no hay run.json: la corrida no terminó"
    run = json.loads(rj.read_text(encoding="utf-8"))
    if "codigo_salida" not in run:  # corridas importadas, con su propio estado
        estado = str(run.get("estado", ""))
        return ("interrumpida" not in estado, "" if "interrumpida" not in estado else estado)
    t = run.get("totales") or {}
    if t:
        if not t.get("total"):
            return False, "no se ejecutó ningún caso"
        if t.get("errores") and t["errores"] == t["total"]:
            return False, f"todos los casos con error de entorno ({t['errores']})"
        return True, ""
    if run["codigo_salida"] != 0:
        return False, f"medición interrumpida (código de salida {run['codigo_salida']})"
    return True, ""


def ultima_valida(ident: str) -> Path | None:
    validas = [c for c in corridas(ident) if validez(c)[0]]
    return validas[-1] if validas else None


@dataclass(frozen=True)
class Bateria:
    ident: str
    tipo: str
    titulo: str
    cwd: str
    comando: str
    #: Qué tiene que estar arriba. "ninguno" = corre en cualquier equipo con el repo.
    requiere: str = "ninguno"
    codigo: tuple[str, ...] = ()
    #: Archivos que la herramienta deja en `cwd` y se copian a la evidencia.
    extras: dict[str, str] = field(default_factory=dict)
    #: Función de tests/evidencias/informes_corrida.py que lee los archivos de la corrida y
    #: escribe su `report.md` (para las mediciones, que no tienen casos que pasen o fallen).
    informe: str | None = None
    #: Espera entre corridas seguidas. La de seguridad prueba el límite de registro (20 por minuto por
    #: IP): sin pausa, la corrida siguiente hereda la ventana de la anterior y recibe 429.
    pausa_s: int = 0


ENTORNO = "entorno aislado (tests/carga/README.md): Supabase local, réplicas de la API, Redis y workers de IA"
PYTEST_TESTS = "uv run -q --project carga --with pytest --with websockets==15.0.1 python -m pytest {d} -v -p no:cacheprovider -o addopts= --junitxml={junit}"

BATERIAS: list[Bateria] = [
    Bateria("UNIT-API", "Unitarias", "API principal: dominio, casos de uso y endpoints con adaptadores en memoria",
            "services/api", "uv run pytest -v -p no:cacheprovider --junitxml={junit}",
            codigo=("services/api/tests/unit", "services/api/tests/integration")),
    Bateria("UNIT-AI", "Unitarias", "Servicio de IA: transcripción, worker de audio, verificación facial (con dobles)",
            "services/ai", "uv run pytest -v -p no:cacheprovider --junitxml={junit}", codigo=("services/ai/tests",)),
    Bateria("UNIT-WEB", "Unitarias", "Web (docente y examen): lógica y componentes",
            "apps/web", "npx vitest run --reporter=default --reporter=junit --outputFile.junit={junit}",
            codigo=("apps/web/src",)),
    Bateria("UNIT-DESKTOP", "Unitarias", "App de escritorio: kiosco, pantallas, procesos, protocolo",
            "apps/desktop", "npx vitest run --reporter=default --reporter=junit --outputFile.junit={junit}",
            codigo=("apps/desktop/src",)),
    Bateria("UNIT-AUTOSCALER", "Unitarias", "Autoescalador del VPS",
            "deploy/autoescalado", "uv run -q --no-project --with pytest python -m pytest -v -p no:cacheprovider --junitxml={junit}",
            codigo=("deploy/autoescalado/test_autoescalador.py",)),
    Bateria("WHITE-BOX", "Caja blanca", "Caminos básicos de las reglas críticas, con cobertura de ramas",
            "services/api", "uv run -q --with pytest-cov pytest ../../tests/caja_blanca -v -p no:cacheprovider --rootdir ../../tests -o addopts= "
            "--cov=proctoring_api.domain --cov=proctoring_api.adapters.inbound.http.rate_limit --cov-branch --cov-report=term --junitxml={junit}",
            codigo=("tests/caja_blanca/test_caja_blanca.py",)),
    Bateria("BLACK-BOX", "Caja negra", "La API desde fuera: particiones, valores límite, tablas de decisión",
            "tests", PYTEST_TESTS.replace("{d}", "caja_negra/test_caja_negra.py"), requiere=ENTORNO, codigo=("tests/caja_negra/test_caja_negra.py",)),
    Bateria("BLACK-BOX-WEB", "Caja negra", "La interfaz con Playwright: particiones y valores límite de cada formulario, con captura de cada mensaje",
            "tests", "uv run -q --project carga --with pytest --with playwright python -m pytest caja_negra/test_caja_negra_web.py -v -p no:cacheprovider -o addopts= --junitxml={junit}",
            requiere="Node y uv en el equipo (levanta una API en memoria y la web en modo prueba; no toca producción)",
            codigo=("tests/caja_negra/test_caja_negra_web.py",)),
    Bateria("FUNCTIONAL", "Funcionales", "Cada funcionalidad contra su requisito",
            "tests", PYTEST_TESTS.replace("{d}", "funcional"), requiere=ENTORNO, codigo=("tests/funcional/test_funcional.py",)),
    Bateria("INTEGRATION", "Integración", "Fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime",
            "tests", PYTEST_TESTS.replace("{d}", "integracion"), requiere=ENTORNO, codigo=("tests/integracion/test_integracion.py",)),
    Bateria("SECURITY", "Seguridad", "Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones",
            "tests", PYTEST_TESTS.replace("{d}", "seguridad"), requiere=ENTORNO, codigo=("tests/seguridad/test_seguridad.py",),
            pausa_s=70),
    Bateria("E2E-WEB", "Extremo a extremo", "Docente y estudiante en navegadores reales",
            "tests", "uv run -q --project carga --with pytest --with playwright python -m pytest e2e/test_e2e_web.py -v -p no:cacheprovider -o addopts= --junitxml={junit}",
            requiere=ENTORNO + " y la web de carga (tests/carga/video/web-local.sh)", codigo=("tests/e2e/test_e2e_web.py",)),
    Bateria("SMOKE-PROD", "Humo", "Producción, solo lectura: dominios, salud, cabeceras",
            "tests", "uv run -q --no-project --with pytest --with httpx --with websockets==15.0.1 --with playwright python -m pytest humo -v -p no:cacheprovider -o addopts= --junitxml={junit}",
            requiere="acceso a internet (producción, solo lectura)", codigo=("tests/humo/test_humo.py",)),
    Bateria("STRESS-STEPS", "Estrés", "Carga escalonada 1→5→10→30→50→100→300 estudiantes con todos los servicios (cámara, audio, transcripción)",
            "tests/carga", "uv run -q --with scikit-image python escalones.py --salida {dir}",
            requiere=ENTORNO, codigo=("tests/carga/escalones.py", "tests/carga/locustfile.py", "tests/carga/completa/ia_audio.py")),
    Bateria("BREAKPOINT", "Estrés hasta la caída", "Examen completo por HTTP de 250 a 3.000 estudiantes hasta que cae, con el autoescalador sumando réplicas",
            "tests/carga", "uv run -q python quiebre.py --salida {dir}", requiere=ENTORNO,
            codigo=("tests/carga/quiebre.py", "tests/carga/locustfile.py", "deploy/autoescalado/autoescalador.py")),
    Bateria("AVAILABILITY", "Disponibilidad", "MTTR con caídas provocadas (una réplica, todas, Redis) y MTBF observado en producción",
            "tests/carga", "uv run -q python disponibilidad.py --salida {dir} --repeticiones 10",
            requiere=ENTORNO + "; sudo sin contraseña para matar procesos; lectura de Docker Swarm de producción",
            codigo=("tests/carga/disponibilidad.py",)),
    Bateria("LIGHTHOUSE", "Rendimiento de la web", "Lighthouse sobre las páginas públicas de producción, escritorio y móvil",
            "tests/web", "bash lighthouse.sh {dir}", requiere="acceso a internet (producción, solo lectura) y Chrome",
            codigo=("tests/web/lighthouse.sh",), informe="lighthouse"),
    Bateria("K6-EDGE", "Carga sobre producción (solo lectura)", "El borde de producción con 250 visitantes, 60 peticiones/s a la API y las defensas (k6)",
            "tests/carga/k6", "bash borde_remoto.sh {dir}", requiere="acceso SSH al VPS (k6 corre allí en Docker)",
            codigo=("tests/carga/k6/borde.js", "tests/carga/k6/borde_remoto.sh"), informe="k6_borde"),
    Bateria("CODE-QUALITY", "Calidad del código", "Cobertura del dominio, complejidad ciclomática y mutación de la API",
            "tests/calidad", "python metricas_codigo.py --salida {dir}", codigo=("tests/calidad/metricas_codigo.py",)),
    Bateria("EFFICACY-IDENTITY", "Eficacia de detección", "Verificación de identidad: motor y umbral de producción sobre los 6.000 pares de LFW",
            "tests/eficacia", "uv run -q --no-project --python 3.12 --with scikit-learn --with opencv-python-headless --with numpy "
            "--with httpx --with pillow python identidad.py --salida {dir}",
            requiere="internet la primera vez (descarga LFW, ~230 MB)",
            codigo=("tests/eficacia/identidad.py", "services/ai/vision/opencv_sface.py", "services/api/src/proctoring_api/domain/identity.py"),
            informe="eficacia_identidad"),
    Bateria("EFFICACY-DESKTOP", "Eficacia de detección", "Pérdida de foco y procesos sospechosos: la app de escritorio real con situaciones provocadas",
            "tests/eficacia", "python escritorio.py --salida {dir}", requiere="Windows y la app compilada (npm run build en apps/desktop)",
            codigo=("tests/eficacia/escritorio.py", "tests/eficacia/escritorio/arnes.cjs", "apps/desktop/src/main/index.ts",
                    "apps/desktop/src/main/processes.ts"), informe="eficacia_escritorio"),
    Bateria("EFFICACY-GAZE", "Eficacia de detección", "Mirada fuera de pantalla: modelo y regla de la web sobre fotos con la pose de la cabeza conocida",
            "tests/eficacia", "uv run -q --no-project --python 3.12 --with mediapipe --with pyarrow --with huggingface_hub --with pillow "
            "--with numpy python mirada.py --salida {dir}", requiere="internet la primera vez (descarga Pointing'04, ~440 MB) y Node",
            codigo=("tests/eficacia/mirada.py", "tests/eficacia/mirada/regla.ts", "apps/web/src/supervision/detectores/vision-core.ts"),
            informe="eficacia_mirada"),
    Bateria("EFFICACY-AI-VOICE", "Eficacia de detección", "Consulta a IA por voz: configuración de producción y condición de similitud con su modelo",
            "tests/eficacia", "python voz.py --salida {dir}", requiere="acceso SSH al VPS (lee la configuración de los workers y usa su imagen)",
            codigo=("tests/eficacia/voz.py", "services/ai/audio_runtime.py", "services/api/src/proctoring_api/domain/audio_analysis.py"),
            informe="eficacia_voz"),
]
POR_ID = {b.ident: b for b in BATERIAS}

#: Qué parte del sistema ejercita cada batería: si usa todos los servicios como un examen real o solo una
#: parte (lo pidió el docente el 05/12). Va en cada `summary.md` y en el índice.
COBERTURA: dict[str, str] = {
    "UNIT-API": "Código de la API aislado, con adaptadores en memoria; sin red ni servicios externos.",
    "UNIT-AI": "Código del servicio de IA aislado, con dobles de los modelos; sin red ni servicios externos.",
    "UNIT-WEB": "Lógica y componentes de la web aislados (vitest); sin navegador real ni API.",
    "UNIT-DESKTOP": "Proceso principal de la app de escritorio aislado (vitest); sin Electron ni API.",
    "UNIT-AUTOSCALER": "El autoescalador aislado, con Docker simulado.",
    "WHITE-BOX": "Las reglas críticas del dominio y el limitador de peticiones, aisladas, con cobertura de ramas.",
    "BLACK-BOX": "Solo la API por HTTP contra el entorno aislado; sin web, cámara ni audio.",
    "BLACK-BOX-WEB": ("La web real en Chromium (formularios de registro, examen, ajustes y curso) contra una API en memoria; "
                      "sin base de datos, cámara ni audio."),
    "FUNCTIONAL": "La API por HTTP contra el entorno aislado, un requisito por caso; sin cámara ni audio reales.",
    "INTEGRATION": ("Todos los servicios reales del entorno aislado: Auth, PostgreSQL/RLS, Storage, Redis, workers de "
                    "IA (transcripción, similitud y rostro) y Realtime; un estudiante a la vez."),
    "SECURITY": "La API, PostgREST y Auth del entorno aislado, con tokens reales y falsos; sin web.",
    "E2E-WEB": ("La web en Chromium real (docente y estudiante) contra el entorno aislado; sin la app de escritorio "
                "ni cámara física."),
    "SMOKE-PROD": "Producción, solo lectura: la web, `/health` de la API, cabeceras y CORS.",
    "STRESS-STEPS": ("Un examen real con todos los servicios a la vez: HTTP de la API, verificación de rostro, "
                     "capturas a Storage y voz con transcripción y similitud en el worker de IA."),
    "LIGHTHOUSE": ("La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo "
                   "lectura; no entra al examen."),
    "K6-EDGE": ("Solo lectura de producción: la página con sus recursos, `/health`, CORS y las defensas (413, 404, 401, "
                "cabeceras). No crea datos ni entra al examen."),
    "EFFICACY-IDENTITY": "El motor facial del worker (YuNet + SFace int8) con el umbral de la API, sobre fotos públicas.",
    "EFFICACY-DESKTOP": "El proceso principal de la app de escritorio: su detector de foco y su monitor de procesos.",
    "EFFICACY-GAZE": "El modelo de rostro de la web y las reglas de vision-core.ts (giro de la cabeza y ojos).",
    "EFFICACY-AI-VOICE": "La configuración de los workers de producción y su modelo de similitud con el enunciado.",
    "CODE-QUALITY": "El código de la API: toda su suite para la cobertura del dominio y el análisis estático para la complejidad.",
    "BREAKPOINT": ("Solo la API por HTTP (examen completo con Locust, sin cámara ni voz) con el autoescalador de producción "
                   "sobre las réplicas del entorno aislado: cuántos estudiantes caben antes de que caiga."),
    "AVAILABILITY": "Réplicas de la API y Redis del entorno aislado (caídas provocadas) y el historial de producción.",
}


def anotar_cobertura() -> None:
    """Pone «Qué cubre» en el `summary.md` de cada corrida, sin volver a correrla."""
    for ident, texto in COBERTURA.items():
        for corrida in corridas(ident):
            resumen = corrida / "summary.md"
            if not resumen.exists():
                continue
            lineas = [x for x in resumen.read_text(encoding="utf-8").splitlines() if not x.startswith("**Qué cubre:**")]
            # Después del título y la línea de tipo/resultado (las dos primeras líneas con contenido).
            con_contenido = [i for i, x in enumerate(lineas) if x.strip()]
            pos = con_contenido[1] + 1 if len(con_contenido) > 1 else len(lineas)
            lineas[pos:pos] = ["", f"**Qué cubre:** {texto}"]
            resumen.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "desconocido"


def _leer_junit(ruta: Path) -> dict[str, object]:
    """Totales y fallas desde JUnit XML (pytest y vitest escriben el mismo formato)."""
    if not ruta.exists():
        return {}
    raiz = ET.parse(ruta).getroot()
    casos = raiz.iter("testcase")
    total = fallas = errores = omitidas = 0
    lista_fallas: list[dict[str, str]] = []
    tiempo = 0.0
    for caso in casos:
        total += 1
        tiempo += float(caso.get("time") or 0)
        nombre = f"{caso.get('classname', '')}::{caso.get('name', '')}"
        for etiqueta, cuenta in (("failure", "f"), ("error", "e"), ("skipped", "s")):
            hijo = caso.find(etiqueta)
            if hijo is None:
                continue
            if cuenta == "f":
                fallas += 1
            elif cuenta == "e":
                errores += 1
            else:
                omitidas += 1
            if cuenta in "fe":
                lista_fallas.append({"caso": nombre, "mensaje": (hijo.get("message") or "").splitlines()[0][:300] if hijo.get("message") else ""})
    return {"total": total, "pasan": total - fallas - errores - omitidas, "fallan": fallas, "errores": errores,
            "omitidas": omitidas, "segundos": round(tiempo, 2), "fallas": lista_fallas}


def _estado(run: dict[str, object]) -> str:
    """Las baterías de medición (estrés, disponibilidad) no tienen casos que pasen o fallen:
    que terminen bien no significa que se cumplan las metas, eso lo dice su report.md."""
    if run.get("totales"):
        return "pasa" if run["codigo_salida"] == 0 else "falla"
    return "medición completa (metas en report.md)" if run["codigo_salida"] == 0 else "medición interrumpida"


def _resumen(b: Bateria, run: dict[str, object], junit: dict[str, object], casos: list[dict[str, object]], carpeta: Path) -> str:
    rel = carpeta.relative_to(RAIZ).as_posix()
    estado = _estado(run).upper() if run.get("totales") else _estado(run)
    lineas = [
        f"# {b.ident} · {b.titulo}",
        "",
        f"**Tipo:** {b.tipo} · **Resultado:** {estado} · **Fecha:** {run['fecha']} · **Commit:** `{run['commit']}` (`{run['rama']}`)",
        "",
        "## Cómo se reproduce",
        "",
        "```bash",
        f"python tests/evidencia.py {b.ident} --corridas 1",
        "```",
        "",
        f"Comando ejecutado en `{b.cwd}/`:",
        "",
        "```bash",
        str(run["comando"]),
        "```",
        "",
        f"Requiere: {b.requiere}.",
        "",
        "## Código de la prueba",
        "",
        *[f"- `{c}`" for c in b.codigo],
        "",
    ]
    if junit:
        lineas += [
            "## Resultados",
            "",
            "| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |",
            "|---:|---:|---:|---:|---:|---:|",
            f"| {junit['total']} | {junit['pasan']} | {junit['fallan']} | {junit['errores']} | {junit['omitidas']} | {junit['segundos']} s |",
            "",
        ]
        fallas = junit.get("fallas") or []
        if fallas:
            lineas += ["### Casos que fallan", ""]
            lineas += [f"- `{f['caso']}`: {f['mensaje']}" for f in fallas]  # type: ignore[index, union-attr]
            lineas.append("")
    if casos:
        lineas += ["## Casos con su identificador", "", "| ID | Prueba | Técnica | Resultado | Descripción |", "|---|---|---|---|---|"]
        for c in casos:
            desc = str(c.get("descripcion", "")).replace("|", "/")[:160]
            lineas.append(f"| {c.get('id')} | `{c.get('prueba')}` | {c.get('tecnica')} | {c.get('resultado')} | {desc} |")
        lineas.append("")
    metricas = carpeta / "metrics.json"
    if metricas.exists():
        lineas += ["## Métricas", "", "Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).", ""]
    lineas += [
        "## Archivos de esta evidencia",
        "",
        *[f"- [`{p.name}`]({p.name})" for p in sorted(carpeta.iterdir()) if p.name != "summary.md"],
        "",
        f"_Generado por `tests/evidencia.py` en `{rel}/`. Duración total de la corrida: {run['duracion_s']} s; código de salida {run['codigo_salida']}._",
        "",
    ]
    return "\n".join(lineas)


def anonimizar_todo() -> None:
    """Pasa `_anonimizar` por todas las corridas (también las de antes de existir el filtro de tokens)."""
    for ident in CARPETA:
        for c in corridas(ident):
            for sub in [c, *[p for p in c.rglob("*") if p.is_dir()]]:
                _anonimizar(sub)


def _ip_vps() -> str:
    """La IP del servidor, sacada del DNS del dominio para no escribirla en el repo."""
    import socket

    try:
        return os.environ.get("PROCTORING_VPS_IP") or socket.gethostbyname("proctoring-upao.me")
    except OSError:
        return ""


_IP_VPS = _ip_vps()


def _anonimizar(carpeta: Path) -> None:
    """Cambia la ruta del equipo por `$REPO` en lo que escribieron las herramientas."""
    variantes = {str(RAIZ), RAIZ.as_posix(), str(RAIZ).replace("\\", "\\\\")}
    for ruta in carpeta.iterdir():
        if ruta.suffix not in (".txt", ".xml", ".json", ".csv", ".html", ".md"):
            continue
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        nuevo = texto
        for v in sorted(variantes, key=len, reverse=True):
            nuevo = nuevo.replace(v, "$REPO")
        for v in (str(Path.home()), Path.home().as_posix(), "/home/ubuntu"):
            nuevo = nuevo.replace(v, "$HOME")
        # Ningún token en la evidencia, ni siquiera la clave pública (anon): un fallo puede imprimir cabeceras.
        nuevo = re.sub(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", "[jwt omitido]", nuevo)
        nuevo = re.sub(r"sb_(secret|publishable)_[A-Za-z0-9_-]{8,}", "[clave omitida]", nuevo)
        # Ni la IP del servidor ni sus alias (sslip.io la lleva en el nombre): la evidencia nombra el dominio.
        nuevo = re.sub(r"(?:web|api)\.\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\.sslip\.io", "[alias del VPS]", nuevo)
        if _IP_VPS:
            nuevo = nuevo.replace(_IP_VPS, "[IP del VPS]")
        if nuevo != texto:
            ruta.write_text(nuevo, encoding="utf-8")


def correr(b: Bateria) -> int:
    carpeta = nueva_corrida(b.ident)
    junit = carpeta / "junit.xml"
    resultados = carpeta / "results.json"
    # Rutas relativas a la carpeta donde corre: la evidencia no lleva la ruta del equipo.
    def rel(ruta: Path) -> str:
        return Path(os.path.relpath(ruta, RAIZ / b.cwd)).as_posix()

    comando = b.comando.format(junit=rel(junit), dir=rel(carpeta))
    entorno = {**os.environ, "RESULTADOS": resultados.as_posix(), "PYTHONUTF8": "1", "NO_COLOR": "1", "FORCE_COLOR": "0",
               # Las capturas de cada caso van con su corrida (no en una carpeta «capturas»: .gitignore las excluye).
               "CAPTURAS": (carpeta / "pantallas").as_posix()}
    print(f"[{b.ident}] {comando}", flush=True)
    inicio = time.time()
    with (carpeta / "output.txt").open("w", encoding="utf-8") as salida:
        proceso = subprocess.run(comando, cwd=RAIZ / b.cwd, shell=True, env=entorno, stdout=salida,
                                 stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    duracion = round(time.time() - inicio, 1)
    _anonimizar(carpeta)
    for origen, nombre in b.extras.items():
        ruta = RAIZ / b.cwd / origen
        if ruta.exists():
            shutil.copy2(ruta, carpeta / nombre)
    run = {
        "id": b.ident, "tipo": b.tipo, "comando": comando, "cwd": b.cwd, "requiere": b.requiere,
        "commit": _git("rev-parse", "--short", "HEAD"), "rama": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "fecha": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "duracion_s": duracion,
        "codigo_salida": proceso.returncode, "python": platform.python_version(), "sistema": platform.platform(),
    }
    datos_junit = _leer_junit(junit)
    run["totales"] = {k: v for k, v in datos_junit.items() if k != "fallas"}
    (carpeta / "run.json").write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    casos = json.loads(resultados.read_text(encoding="utf-8")).get("casos", []) if resultados.exists() else []
    (carpeta / "summary.md").write_text(_resumen(b, run, datos_junit, casos, carpeta), encoding="utf-8")
    if b.informe:
        sys.path.insert(0, str(RAIZ / "tests" / "evidencias"))
        import informes_corrida  # noqa: PLC0415

        getattr(informes_corrida, b.informe)(carpeta)
    resumen = run["totales"] or {}
    print(f"[{b.ident}] código {proceso.returncode} · {resumen} · {carpeta.relative_to(RAIZ).as_posix()}", flush=True)
    return proceso.returncode


def _datos(ident: str, corrida: Path) -> dict[str, object]:
    rj = corrida / "run.json"
    return json.loads(rj.read_text(encoding="utf-8")) if rj.exists() else {}


def _casos_por_corrida(corrida: Path) -> dict[str, str]:
    """caso → resultado (pasa / falla / omitida), leído del junit.xml de la corrida."""
    ruta = corrida / "junit.xml"
    if not ruta.exists():
        return {}
    salida = {}
    for caso in ET.parse(ruta).getroot().iter("testcase"):
        nombre = f"{caso.get('classname', '')}::{caso.get('name', '')}"
        estado = "pasa"
        for etiqueta, valor in (("failure", "falla"), ("error", "falla"), ("skipped", "omitida")):
            if caso.find(etiqueta) is not None:
                estado = valor
        salida[nombre] = estado
    return salida


def consolidar(por_caso: list[dict[str, str]]) -> dict[str, Any]:
    """Junta los resultados de varias corridas caso por caso.

    Un caso cuenta en las corridas en que existe: los que se agregaron después de la primera no la
    hacen «fallar». Una omisión a propósito (skip) no es un fallo.
    """
    nombres = sorted(set().union(*por_caso))
    siempre_fallan, inestables, sin_fallar, omitidos = [], [], 0, 0
    for n in nombres:
        estados = [pc[n] for pc in por_caso if n in pc]
        if all(e == "omitida" for e in estados):
            omitidos += 1
        elif "falla" not in estados:
            sin_fallar += 1
        elif all(e == "falla" for e in estados):
            siempre_fallan.append(n)
        else:
            inestables.append(n)
    nuevos = sum(1 for n in nombres if n not in por_caso[0])
    return {"total": len(nombres), "sin_fallar": sin_fallar, "omitidos": omitidos, "nuevos": nuevos,
            "siempre_fallan": siempre_fallan, "inestables": inestables}


def resumen_corridas(ident: str) -> None:
    """`tests/<tipo>/corridas/<ID>/README.md`: todas las corridas, cuáles valen y qué dicen juntas."""
    lista = corridas(ident)
    if not lista:
        return
    b = POR_ID.get(ident)
    ultimo = _datos(ident, lista[-1])
    titulo = b.titulo if b else str(ultimo.get("titulo", ident))
    filas, validas = [], []
    for c in lista:
        run = _datos(ident, c)
        ok, motivo = validez(c)
        if ok:
            validas.append(c)
        t = run.get("totales") or {}
        casos = f"{t.get('pasan')}/{t.get('total')}" if t else "—"
        resultado = _estado(run) if "codigo_salida" in run else str(run.get("estado", "—"))
        informe = "report.md" if (c / "report.md").exists() else "summary.md"
        # `nota.txt`: lo que explica una corrida válida con fallos (por ejemplo, una caída externa).
        nota = (c / "nota.txt").read_text(encoding="utf-8").strip() if (c / "nota.txt").exists() else ""
        filas.append(f"| [{c.name}]({c.name}/{informe}) | {str(run.get('fecha', '—'))[:16].replace('T', ' ')} | "
                     f"`{run.get('commit', '—')}` | {resultado} | {casos} | {run.get('duracion_s', '—')} s | "
                     f"{'sí' if ok else 'no'} | {motivo or nota or '—'} |")
    consolidado: list[str] = []
    por_caso = [_casos_por_corrida(c) for c in validas]
    if por_caso and any(por_caso):
        c = consolidar(por_caso)
        consolidado = [
            f"Sobre {'la única corrida válida' if len(validas) == 1 else f'las **{len(validas)} corridas válidas**'}: "
            f"**{c['sin_fallar']} de {c['total']} casos no fallaron en ninguna corrida**"
            + (f" ({c['omitidos']} omitidos a propósito)" if c["omitidos"] else "")
            + (f"; {c['nuevos']} casos se agregaron después de la primera corrida y solo están en las siguientes" if c["nuevos"] else "")
            + ".", "",
        ]
        if c["siempre_fallan"]:
            consolidado += ["Fallan en todas las corridas en que existen (defecto real, documentado):", "",
                            *[f"- `{n}`" for n in c["siempre_fallan"]], ""]
        if c["inestables"]:
            consolidado += ["Resultado distinto entre corridas (inestables):", "",
                            *[f"- `{n}`: " + ", ".join(f"{cv.name} {pc.get(n, '—')}" for cv, pc in zip(validas, por_caso)) for n in c["inestables"]], ""]
        if not c["siempre_fallan"] and not c["inestables"]:
            consolidado += ["Ningún caso cambió de resultado entre corridas: la prueba es determinística.", ""]
    elif validas:
        consolidado = [f"{len(validas)} corridas válidas. Cada medición tiene su `report.md`; el informe técnico cita la "
                       f"última válida ({validas[-1].name}).", ""]
    cobertura = COBERTURA.get(ident) or str(ultimo.get("cobertura", ""))
    codigo = ", ".join(f"`{c}`" for c in b.codigo) if b else f"`{ultimo.get('codigo', '—')}`"
    texto = [
        f"# {ident} — {titulo}", "",
        f"- **Qué cubre:** {cobertura}" if cobertura else "",
        f"- **Código:** {codigo}",
        f"- **Cómo se repite:** `python tests/evidencia.py {ident} --corridas 3`" if b else
        f"- **Cómo se obtuvo:** `{ultimo.get('comando', '—')}`",
        f"- **Requiere:** {b.requiere}" if b else "",
        "",
        "## Corridas", "",
        "| Corrida | Fecha (UTC) | Commit | Resultado | Casos que pasan | Duración | Válida | Motivo o nota |",
        "|---|---|---|---|---:|---:|---|---|",
        *filas, "",
        "## Resultado consolidado", "",
        *consolidado,
        "Cada corrida guarda la salida completa de la herramienta (`output.txt`), los casos (`junit.xml`, "
        "`results.json`), qué se corrió (`run.json`) y su resumen (`summary.md`); las mediciones, además, sus "
        "archivos de la herramienta y `report.md`.", "",
    ]
    (dir_bateria(ident) / "README.md").write_text("\n".join(x for x in texto if x is not None) + "\n", encoding="utf-8")


MARCA_INICIO, MARCA_FIN = "<!-- corridas:inicio -->", "<!-- corridas:fin -->"


def readme_carpeta(carpeta: str) -> None:
    """Pone en el README de cada carpeta de pruebas la lista de sus corridas (entre marcas)."""
    ids = [i for i, c in CARPETA.items() if c == carpeta and corridas(i)]
    if not ids:
        return
    readme = RAIZ / carpeta / "README.md"
    previo = readme.read_text(encoding="utf-8") if readme.exists() else f"# {Path(carpeta).name}\n"
    filas = []
    for i in ids:
        lista = corridas(i)
        validas = [c for c in lista if validez(c)[0]]
        run = _datos(i, validas[-1] if validas else lista[-1])
        resultado = _estado(run) if "codigo_salida" in run else str(run.get("estado", "—"))
        filas.append(f"| [{i}](corridas/{i}/README.md) | {len(lista)} | {len(validas)} | {resultado} |")
    bloque = "\n".join([MARCA_INICIO, "", "## Corridas y logs", "",
                        "Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles "
                        "valen y qué dicen juntas.", "",
                        "| Prueba | Corridas | Válidas | Última válida |", "|---|---:|---:|---|", *filas, "", MARCA_FIN])
    if MARCA_INICIO in previo:
        a, _, resto = previo.partition(MARCA_INICIO)
        _, _, despues = resto.partition(MARCA_FIN)
        nuevo = a + bloque + despues
    else:
        nuevo = previo.rstrip() + "\n\n" + bloque + "\n"
    readme.write_text(nuevo, encoding="utf-8")


def indice() -> None:
    """Resúmenes por prueba, README de cada carpeta y `docs/evidence/README.md` como índice general."""
    anotar_cobertura()
    for ident in CARPETA:
        resumen_corridas(ident)
    for carpeta in sorted(set(CARPETA.values())):
        readme_carpeta(carpeta)
    filas = []
    for ident in CARPETA:
        lista = corridas(ident)
        if not lista:
            continue
        validas = [c for c in lista if validez(c)[0]]
        ultima = validas[-1] if validas else lista[-1]
        run = _datos(ident, ultima)
        b = POR_ID.get(ident)
        t = run.get("totales") or {}
        cifras = f"{t.get('pasan', '?')}/{t.get('total', '?')}" if t else "—"
        estado = _estado(run) if "codigo_salida" in run else str(run.get("estado", "—"))
        rel = (Path("..") / ".." / dir_bateria(ident).relative_to(RAIZ)).as_posix()
        filas.append(f"| [{ident}]({rel}/README.md) | {b.tipo if b else run.get('tipo', '')} | "
                     f"{b.titulo if b else run.get('titulo', '')} | {COBERTURA.get(ident) or run.get('cobertura', '')} | "
                     f"{len(lista)} ({len(validas)} válidas) | {estado} | {cifras} | {str(run.get('fecha', ''))[:10]} · `{run.get('commit', '')}` |")
    texto = "\n".join([
        "# Evidencias de las pruebas",
        "",
        "Las corridas viven junto al código de cada prueba, en `tests/<tipo>/corridas/<ID>/`: una carpeta por",
        "corrida, con la salida completa de la herramienta, y un README que resume todas (cuáles valen, cuáles",
        "no y por qué). Nada se escribe a mano: lo genera `python tests/evidencia.py`.",
        "",
        "| ID | Tipo | Qué prueba | Qué cubre | Corridas | Última válida | Casos que pasan | Fecha · commit |",
        "|---|---|---|---|---:|---|---:|---|",
        *filas,
        "",
    ])
    DESTINO.mkdir(parents=True, exist_ok=True)
    (DESTINO / "README.md").write_text(texto, encoding="utf-8")


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("ids", nargs="*")
    a.add_argument("--list", action="store_true")
    a.add_argument("--locales", action="store_true", help="todas las que no necesitan el entorno aislado ni internet")
    a.add_argument("--corridas", type=int, default=1, help="cuántas corridas seguidas de cada batería")
    a.add_argument("--indice", action="store_true", help="solo regenerar resúmenes e índice")
    args = a.parse_args()
    if args.indice:
        indice()
        return 0
    if args.list:
        for b in BATERIAS:
            print(f"{b.ident:16} {b.tipo:18} requiere: {b.requiere}")
        return 0
    elegidas = [b for b in BATERIAS if b.requiere == "ninguno"] if args.locales else []
    for i in args.ids:
        if i not in POR_ID:
            print(f"No existe la batería {i}. Usa --list.", file=sys.stderr)
            return 2
        elegidas.append(POR_ID[i])
    if not elegidas:
        a.print_help()
        return 2
    codigo = 0
    for b in elegidas:
        for i in range(args.corridas):
            if i and b.pausa_s:
                print(f"[{b.ident}] pausa de {b.pausa_s} s antes de la corrida siguiente", flush=True)
                time.sleep(b.pausa_s)
            codigo |= correr(b) != 0
    indice()
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
