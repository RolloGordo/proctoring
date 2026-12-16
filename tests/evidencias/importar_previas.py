"""Lleva a `docs/evidence/` las dos corridas del 02/12/2026 que no rehace `tests/evidencia.py`.

    python tests/evidencias/importar_previas.py <pruebas-out/ev>

- LOAD: la prueba de carga con Locust (60, 300 y 1.020 estudiantes rindiendo a la vez). Copia el HTML y
  los CSV de Locust, los CSV de recursos, la salida de consola y las capturas.
- EXPLORATORY-AGENTS: las exploratorias con tres agentes de IA y la reproducción independiente de cada
  hallazgo. Copia escenarios.json, repro.json y las capturas.

`summary.md` y `run.json` salen solo de esos archivos; la columna «Se vuelve a probar en» enlaza el caso de
`docs/evidence/SECURITY` que hoy comprueba que el hallazgo ya no se reproduce.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "tests"))
from evidencia import dir_bateria  # noqa: E402


def destino(ident: str) -> Path:
    """Estas corridas son históricas: van como la primera corrida de su prueba."""
    return dir_bateria(ident) / "corrida-01"


def enlace(desde: str, hacia: Path) -> str:
    import os

    return Path(os.path.relpath(hacia, destino(desde))).as_posix()
FECHA_ISO = "2026-12-02"

# Hallazgo → caso de la batería SECURITY que lo comprueba hoy (tests/seguridad/test_seguridad.py).
REPRUEBA = {
    "AS-H01": "SEC-01, SEC-10",
    "AS-H02": "SEC-06",
    "AS-H03": "SEC-07",
    "AS-H04": "SEC-01",
    "AS-H06": "SEC-03",
    "AS-H07": "SEC-09",
    "AT-05": "SEC-03",
    "AT-09": "SEC-06",
    "AT-11": "SEC-01",
    "AT-13": "SEC-01",
    "AT-14": "SEC-01",
    "AT-34": "SEC-03",
    "AD-02": "SEC-15",
    "AD-03": "UNIT-WEB (apps/web/src/lib/numero.test.ts)",
    # Corregidos en EN-038 (11/12/2026); el caso que lo comprueba va entre paréntesis.
    "AD-01": "UNIT-API (tests/integration/http/test_grading_flow.py::TestElDocenteCalificaElDesarrollo)",
    "AD-04": "UNIT-API (tests/integration/http/test_courses.py::TestQuitarDelCurso)",
    "AD-05": "UNIT-API (tests/unit/application/test_edit_exam_session.py::TestCuantasPreguntasRecibe)",
    "AD-08": "UNIT-WEB (apps/web/src/lib/formato.test.ts, cantidad y puntos)",
    "AD-09": "UNIT-WEB (apps/web/src/lib/formato.test.ts, nombreDecision)",
    "AD-10": "aria-label por estudiante en apps/web/src/pages/Participantes.tsx (sin prueba automática)",
    "AT-19": "UNIT-API (tests/integration/http/test_supervision_heartbeat.py) y UNIT-DESKTOP (latido.test.ts)",
    "AT-20": "UNIT-API (tests/integration/http/test_supervision_heartbeat.py::TestFirmaDeLaApp); límites en ADR-0012",
    "AT-32": "UNIT-API (test_grading_flow.py::TestUmbralesQueVeElEstudiante); umbrales de cámara aceptados en ADR-0012",
    "AS-H05": "UNIT-API (tests/unit/domain/test_event.py::TestEvidencePath)",
}

#: Atendidos solo en parte: lo que queda abierto está escrito en ADR-0012.
MITIGADOS = frozenset({"AT-20", "AT-32"})
#: Corregidos sin un caso automático que lo compruebe.
SIN_PRUEBA = frozenset({"AD-10"})

# La corrida original citaba las carpetas con sus nombres de entonces.
RUTAS_ACTUALES = {
    "loadtests/": "tests/carga/",
    "pruebas/": "tests/",
    "scratchpad/agente-docente, agente-tramposo y agente-atacante (scripts, capturas y hallazgos.json de cada agente)":
        "carpetas de trabajo de los tres agentes, fuera del repositorio (sus capturas y escenarios.json están en esta carpeta)",
}


def rutas_actuales(texto: str) -> str:
    for antes, ahora in RUTAS_ACTUALES.items():
        texto = texto.replace(antes, ahora)
    return texto


def commit_de_la_fecha() -> str:
    salida = subprocess.run(
        ["git", "log", "-1", "--format=%h", f"--until={FECHA_ISO}T23:59:59"],
        cwd=RAIZ, capture_output=True, text=True, check=True,
    )
    return salida.stdout.strip()


def copiar(origen: Path, destino: Path) -> list[str]:
    destino.mkdir(parents=True, exist_ok=True)
    nombres = []
    for f in sorted(origen.iterdir()):
        if f.is_file():
            shutil.copy2(f, destino / f.name)
            nombres.append(f.name)
    return nombres


def tabla_metricas(metricas: list[dict[str, str]]) -> list[str]:
    filas = ["| Métrica | Valor | Meta | Evaluación |", "|---|---|---|---|"]
    filas += [f"| {m['metrica']} | {m['valor']} | {m['meta']} | {m['evaluacion']} |" for m in metricas]
    return filas


COBERTURA = {
    "LOAD": ("Solo la API por HTTP, como la usa un examen real: ingreso con código, sala de espera, preguntas, "
             "respuestas, señales JSON y entrega, más el docente refrescando la sala y las alertas. **No** incluye "
             "cámara, audio, transcripción ni Realtime: los 1.020 estudiantes no son «con todo encendido». Eso lo "
             "miden STRESS-STEPS (todos los servicios) y AI-VOICE-QUEUE (la voz)."),
    "EXPLORATORY-AGENTS": ("La web, la API y PostgREST del entorno aislado, usados por tres agentes como los usaría "
                           "una persona (Chrome real y peticiones directas); sin la app de escritorio."),
}


def escribir(ident: str, tipo: str, titulo: str, estado: str, d: dict[str, Any], cuerpo: list[str], archivos: list[str], commit: str) -> None:
    carpeta = destino(ident)
    run = {
        "id": ident,
        "tipo": tipo,
        "titulo": titulo,
        "fecha": f"{FECHA_ISO}T00:00:00",
        "commit": commit,
        "comando": f"python tests/evidencias/importar_previas.py pruebas-out/ev  (corrida original: {rutas_actuales(d['listado_tecnico']['archivos'])})",
        "estado": estado,
        "cobertura": COBERTURA[ident],
    }
    (carpeta / "run.json").write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    texto = [
        f"# {ident} — {titulo}",
        "",
        f"- **Tipo:** {tipo}",
        f"- **Fecha de la corrida:** {d['fecha']} · commit `{commit}`",
        f"- **Qué cubre:** {COBERTURA[ident]}",
        f"- **Entorno:** {d['hw_sw']}",
        f"- **Código:** {rutas_actuales(d['listado_tecnico']['archivos'])}",
        "",
        d["descripcion"],
        "",
        *[f"- {q}" for q in d["que_se_prueba"]],
        "",
        "## Resultados",
        "",
        *tabla_metricas(d["metricas"]),
        "",
        *cuerpo,
        "## Archivos de esta carpeta",
        "",
        *[f"- `{a}`" for a in archivos],
        "",
    ]
    (carpeta / "summary.md").write_text("\n".join(texto), encoding="utf-8")


def carga(ev: Path, commit: str) -> None:
    d = json.loads((ev / "carga" / "escenarios.json").read_text(encoding="utf-8"))
    archivos = copiar(ev / "carga", destino("LOAD"))
    cuerpo = ["## Escenarios", ""]
    for e in d["escenarios"]:
        cuerpo += [f"### {e['nombre']}", "", e["datos_entrada"], "", e["resumen_resultados"], ""]
    cuerpo += ["## Lo que no cumplió", "", *[f"- {x}" for x in d["listado_tecnico"]["errores"]], ""]
    escribir("LOAD", "Carga", "Exámenes completos con 60, 300 y 1.020 estudiantes a la vez (Locust)", "medición completa (metas en summary.md)", d, cuerpo, archivos, commit)


def agentes(ev: Path, commit: str) -> None:
    d = json.loads((ev / "agentes" / "escenarios.json").read_text(encoding="utf-8"))
    repro: dict[str, str] = json.loads((ev / "agentes-repro" / "repro.json").read_text(encoding="utf-8"))
    archivos = copiar(ev / "agentes", destino("EXPLORATORY-AGENTS"))
    destino_repro = destino("EXPLORATORY-AGENTS") / "repro"
    archivos += [f"repro/{a}" for a in copiar(ev / "agentes-repro", destino_repro)]
    cuerpo = [
        "## Hallazgos confirmados",
        "",
        "| Hallazgo | Reproducción independiente (02/12) | Estado hoy |",
        "|---|---|---|",
    ]
    errores = d["listado_tecnico"]["errores"]
    total = len(errores)
    abiertos = mitigados = 0
    for h in errores:
        ident = h.split(" ", 1)[0]
        if ident in MITIGADOS:
            estado = f"Mitigado; {REPRUEBA[ident]}"
            mitigados += 1
        elif ident in SIN_PRUEBA:
            estado = f"Corregido; {REPRUEBA[ident]}"
        elif ident in REPRUEBA:
            estado = f"Corregido; lo comprueba {REPRUEBA[ident]}"
        else:
            estado = "Sin corregir"
            abiertos += 1
        cuerpo.append(f"| {h} | {repro.get(ident, '—')} | {estado} |")
    corregidos = total - abiertos - mitigados
    cuerpo += [
        "",
        f"**{corregidos} de {total} corregidos, {mitigados} mitigados y {abiertos} sin corregir.** "
        "Cada corregido, salvo el que se indica, tiene un caso automático que falla si el hallazgo vuelve "
        f"(los SEC-xx están en [SECURITY]({enlace('EXPLORATORY-AGENTS', dir_bateria('SECURITY') / 'README.md')})). "
        "Lo que queda abierto de los mitigados está en "
        f"[ADR-0012]({enlace('EXPLORATORY-AGENTS', RAIZ / 'docs' / 'adr' / '0012-limites-de-confiar-en-el-cliente.md')}).",
        "",
        "## Agentes",
        "",
    ]
    for e in d["escenarios"]:
        cuerpo += [f"### {e['nombre']}", "", e["entorno"], "", e["resumen_resultados"], ""]
    escribir("EXPLORATORY-AGENTS", "Exploratorias con agentes de IA", "Tres agentes autónomos (docente, tramposo, atacante)", f"{corregidos} corregidos, {mitigados} mitigados, {abiertos} sin corregir (de {total})", d, cuerpo, archivos, commit)


def main() -> int:
    ev = Path(sys.argv[1])
    commit = commit_de_la_fecha()
    carga(ev, commit)
    agentes(ev, commit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
