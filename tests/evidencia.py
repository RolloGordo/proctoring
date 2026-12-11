"""Corre una batería de pruebas y deja su evidencia en `docs/evidence/<ID>/`.

Uso (desde la raíz del repo):

    python tests/evidencia.py --list            # qué baterías hay y qué necesita cada una
    python tests/evidencia.py UNIT-API          # una
    python tests/evidencia.py UNIT-API UNIT-WEB # varias
    python tests/evidencia.py --locales         # todas las que no necesitan el entorno aislado

Cada carpeta queda así, siempre con los mismos nombres para que el informe pueda
citarlos:

    docs/evidence/<ID>/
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
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "docs" / "evidence"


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
            "tests", PYTEST_TESTS.replace("{d}", "caja_negra"), requiere=ENTORNO, codigo=("tests/caja_negra/test_caja_negra.py",)),
    Bateria("FUNCTIONAL", "Funcionales", "Cada funcionalidad contra su requisito",
            "tests", PYTEST_TESTS.replace("{d}", "funcional"), requiere=ENTORNO, codigo=("tests/funcional/test_funcional.py",)),
    Bateria("INTEGRATION", "Integración", "Fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime",
            "tests", PYTEST_TESTS.replace("{d}", "integracion"), requiere=ENTORNO, codigo=("tests/integracion/test_integracion.py",)),
    Bateria("SECURITY", "Seguridad", "Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones",
            "tests", PYTEST_TESTS.replace("{d}", "seguridad"), requiere=ENTORNO, codigo=("tests/seguridad/test_seguridad.py",)),
    Bateria("E2E-WEB", "Extremo a extremo", "Docente y estudiante en navegadores reales",
            "tests", "uv run -q --project carga --with pytest --with playwright python -m pytest e2e/test_e2e_web.py -v -p no:cacheprovider -o addopts= --junitxml={junit}",
            requiere=ENTORNO + " y la web de carga (tests/carga/video/web-local.sh)", codigo=("tests/e2e/test_e2e_web.py",)),
    Bateria("SMOKE-PROD", "Humo", "Producción, solo lectura: dominios, salud, cabeceras",
            "tests", "uv run -q --no-project --with pytest --with httpx --with websockets==15.0.1 --with playwright python -m pytest humo -v -p no:cacheprovider -o addopts= --junitxml={junit}",
            requiere="acceso a internet (producción, solo lectura)", codigo=("tests/humo/test_humo.py",)),
    Bateria("STRESS-STEPS", "Estrés", "Carga escalonada 1→5→10→30→50→100→300 estudiantes con todos los servicios (cámara, audio, transcripción)",
            "tests/carga", "uv run -q --with scikit-image python escalones.py --salida {dir}",
            requiere=ENTORNO, codigo=("tests/carga/escalones.py", "tests/carga/locustfile.py", "tests/carga/completa/ia_audio.py")),
    Bateria("AVAILABILITY", "Disponibilidad", "MTTR con caídas provocadas (una réplica, todas, Redis) y MTBF observado en producción",
            "tests/carga", "uv run -q python disponibilidad.py --salida {dir}",
            requiere=ENTORNO + "; sudo sin contraseña para matar procesos; lectura de Docker Swarm de producción",
            codigo=("tests/carga/disponibilidad.py",)),
]
POR_ID = {b.ident: b for b in BATERIAS}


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
        f"python tests/evidencia.py {b.ident}",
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


def _anonimizar(carpeta: Path) -> None:
    """Cambia la ruta del equipo por `$REPO` en lo que escribieron las herramientas."""
    variantes = {str(RAIZ), RAIZ.as_posix(), str(RAIZ).replace("\\", "\\\\")}
    for ruta in carpeta.iterdir():
        if ruta.suffix not in (".txt", ".xml", ".json", ".csv", ".html"):
            continue
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        nuevo = texto
        for v in sorted(variantes, key=len, reverse=True):
            nuevo = nuevo.replace(v, "$REPO")
        for v in (str(Path.home()), Path.home().as_posix()):
            nuevo = nuevo.replace(v, "$HOME")
        if nuevo != texto:
            ruta.write_text(nuevo, encoding="utf-8")


def correr(b: Bateria) -> int:
    carpeta = DESTINO / b.ident
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir(parents=True)
    junit = carpeta / "junit.xml"
    resultados = carpeta / "results.json"
    # Rutas relativas a la carpeta donde corre: la evidencia no lleva la ruta del equipo.
    def rel(ruta: Path) -> str:
        return Path(os.path.relpath(ruta, RAIZ / b.cwd)).as_posix()

    comando = b.comando.format(junit=rel(junit), dir=rel(carpeta))
    entorno = {**os.environ, "RESULTADOS": resultados.as_posix(), "PYTHONUTF8": "1", "NO_COLOR": "1", "FORCE_COLOR": "0"}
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
    resumen = run["totales"] or {}
    print(f"[{b.ident}] código {proceso.returncode} · {resumen} · {carpeta.relative_to(RAIZ).as_posix()}", flush=True)
    return proceso.returncode


def indice() -> None:
    """`docs/evidence/README.md`: una fila por evidencia que existe, con su resultado."""
    filas = []
    for b in BATERIAS:
        run_json = DESTINO / b.ident / "run.json"
        if not run_json.exists():
            filas.append(f"| {b.ident} | {b.tipo} | {b.titulo} | sin correr | | |")
            continue
        run = json.loads(run_json.read_text(encoding="utf-8"))
        t = run.get("totales") or {}
        cifras = f"{t.get('pasan', '?')}/{t.get('total', '?')}" if t else "—"
        estado = _estado(run)
        filas.append(f"| [{b.ident}]({b.ident}/summary.md) | {b.tipo} | {b.titulo} | {estado} | {cifras} | {run['fecha'][:10]} · `{run['commit']}` |")
    # Corridas que este script no rehace (tests/evidencias/importar_previas.py): traen su propio estado.
    for run_json in sorted(DESTINO.glob("*/run.json")):
        if run_json.parent.name in POR_ID:
            continue
        run = json.loads(run_json.read_text(encoding="utf-8"))
        ident = run_json.parent.name
        filas.append(f"| [{ident}]({ident}/summary.md) | {run['tipo']} | {run['titulo']} | {run['estado']} | — | {run['fecha'][:10]} · `{run['commit']}` |")
    texto = "\n".join([
        "# Evidencias de las pruebas",
        "",
        "Cada carpeta la genera `python tests/evidencia.py <ID>` a partir de una corrida real; nada se",
        "escribe a mano. El código de cada prueba está en `tests/` (o en la suite del servicio, para las",
        "unitarias) y cada `summary.md` dice qué comando la produjo, en qué commit y con qué resultado.",
        "",
        "| ID | Tipo | Qué prueba | Resultado | Casos que pasan | Corrida |",
        "|---|---|---|---|---:|---|",
        *filas,
        "",
    ])
    (DESTINO / "README.md").write_text(texto, encoding="utf-8")


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("ids", nargs="*")
    a.add_argument("--list", action="store_true")
    a.add_argument("--locales", action="store_true", help="todas las que no necesitan el entorno aislado ni internet")
    args = a.parse_args()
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
    DESTINO.mkdir(parents=True, exist_ok=True)
    codigo = 0
    for b in elegidas:
        codigo |= correr(b) != 0
    indice()
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
