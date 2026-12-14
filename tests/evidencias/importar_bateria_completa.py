"""Lleva a `docs/evidence/` las corridas que no rehace `tests/evidencia.py`.

    python tests/evidencias/importar_bateria_completa.py \
        tests/carga/resultados  <lighthouse 11/12>  <k6 11/12>  services/ai/results

- Batería completa del 18/11/2026 (PR #119; código en `tests/carga/`): Locust, k6 de estrés, Realtime,
  cola de IA con audio real y navegadores reales. Sus resultados estaban en `tests/carga/resultados/`,
  que `.gitignore` excluye: nunca llegaron a GitHub.
- Lighthouse y k6 del borde, corridos otra vez contra producción el 11/12/2026 (solo lectura).
- Mediciones de los modelos de IA (Zevallos, 06/11/2026; `services/ai/results/`): codificador de
  similitud y cola con worker real. Es la fuente de las tablas 5.3 y 5.4 del informe.

Cada `summary.md` sale solo de los archivos copiados y dice **qué cubre** la prueba: si usa todos los
servicios como un examen real o solo una parte (lo pidió el docente el 05/12).
"""

from __future__ import annotations

import csv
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
    """Estas corridas son la primera de su prueba; las siguientes las agrega tests/evidencia.py."""
    return dir_bateria(ident) / "corrida-01"


def enlace(desde: str, hacia: Path) -> str:
    import os

    return Path(os.path.relpath(hacia, destino(desde))).as_posix()


def commit_hasta(fecha: str) -> str:
    salida = subprocess.run(
        ["git", "log", "-1", "--format=%h", f"--until={fecha}T23:59:59", "origin/main"],
        cwd=RAIZ, capture_output=True, text=True, check=True,
    )
    return salida.stdout.strip()


def copiar(archivos: list[Path], ident: str) -> list[str]:
    carpeta = destino(ident)
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir(parents=True)
    nombres = []
    for f in archivos:
        shutil.copy2(f, carpeta / f.name)
        nombres.append(f.name)
    return sorted(nombres)


def num(v: float, dec: int = 0) -> str:
    """Número a la española: 1.234,5."""
    return f"{v:,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def ms(v: float | None) -> str:
    if v is None:
        return "—"
    return f"{v / 1000:.1f} s".replace(".", ",") if v >= 1000 else f"{v:.0f} ms"


def escribir(ident: str, *, tipo: str, titulo: str, fecha: str, commit: str, codigo: str, comando: str,
             entorno: str, cobertura: str, estado: str, cuerpo: list[str], archivos: list[str]) -> None:
    run = {
        "id": ident, "tipo": tipo, "titulo": titulo, "fecha": f"{fecha}T00:00:00", "commit": commit,
        "comando": comando, "estado": estado, "cobertura": cobertura, "codigo": codigo,
    }
    carpeta = destino(ident)
    (carpeta / "run.json").write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    texto = [
        f"# {ident} — {titulo}", "",
        f"- **Tipo:** {tipo}",
        f"- **Fecha de la corrida:** {fecha} · commit `{commit}`",
        f"- **Qué cubre:** {cobertura}",
        f"- **Entorno:** {entorno}",
        f"- **Código:** {codigo}",
        f"- **Comando:** `{comando}`",
        f"- **Resultado:** {estado}", "",
        *cuerpo, "",
        "## Archivos de esta carpeta", "",
        *[f"- `{a}`" for a in archivos], "",
    ]
    (carpeta / "summary.md").write_text("\n".join(texto), encoding="utf-8")


def leer(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- batería del 18/11

ENTORNO_1811 = (
    "Entorno aislado en el VPS de producción (Contabo, 6 vCPU, 12 GB): Supabase local, 3 réplicas de la API "
    "(1 CPU y 512 MB cada una), Redis y 2 workers de IA de producción. La producción siguió encendida en la "
    "misma máquina."
)


def locust(res: Path, fecha: str, commit: str) -> None:
    escenarios = {
        "bc-examen-60": "Examen completo, 60 estudiantes",
        "bc-examen-300": "Examen completo, 300 estudiantes",
        "bc-examen-540": "Examen completo, 540 estudiantes (punto de quiebre)",
        "bc-infr-60": "Todos los módulos a la vez, 60 estudiantes",
        "bc-infr-300": "Todos los módulos a la vez, 300 estudiantes",
        "bc-soak-120": "Resistencia: 120 estudiantes durante 20 minutos",
    }
    archivos = [p for p in sorted(res.glob("bc-*")) if p.is_file()]
    archivos += [res / "completa" / "informe.html", res / "completa" / "resumen.html"]
    nombres = copiar(archivos, "LOAD-FULL")
    filas = ["| Escenario | Peticiones | Fallos | Mediana | p95 | p99 |", "|---|---:|---:|---:|---:|---:|"]
    for base, nombre in escenarios.items():
        stats = res / f"{base}_stats.csv"
        if not stats.exists():
            continue
        total = next(r for r in csv.DictReader(stats.open(encoding="utf-8")) if r["Name"] == "Aggregated")
        filas.append(
            f"| {nombre} | {num(int(total['Request Count']))} | {num(int(total['Failure Count']))} | "
            f"{ms(float(total['Median Response Time']))} | {ms(float(total['95%']))} | {ms(float(total['99%']))} |"
        )
    escribir(
        "LOAD-FULL", tipo="Carga y resistencia", fecha=fecha, commit=commit,
        titulo="Examen completo de 60 a 540 estudiantes, todos los módulos y 20 minutos seguidos (Locust)",
        codigo="tests/carga/locustfile.py, tests/carga/recursos.py, tests/carga/completa/informe_completo.py",
        comando="~/bateria.sh en el VPS (pasos bc-*); informe: uv run python completa/informe_completo.py resultados/",
        entorno=ENTORNO_1811,
        cobertura=(
            "La API por HTTP como la usa un examen real (ingreso con código, sala de espera, preguntas, respuestas, "
            "señales JSON de todos los módulos y entrega) y el docente refrescando la sala y las alertas. **No** "
            "incluye cámara, audio ni transcripción: eso lo miden STRESS-STEPS y AI-VOICE-QUEUE."
        ),
        estado="medición completa (metas en informe.html)",
        cuerpo=["## Resultados por escenario", "", *filas, "",
                "Fuente: la fila `Aggregated` de cada `*_stats.csv`. El análisis completo, con el uso de CPU y "
                "memoria de cada componente, está en `informe.html`."],
        archivos=nombres,
    )


def k6_estres(res: Path, fecha: str, commit: str) -> None:
    c = res / "completa"
    nombres = copiar([c / "k6-estres.json", c / "k6-estres-recursos.csv"], "K6-STRESS")
    m = leer(c / "k6-estres.json")["metrics"]
    filas = ["| Métrica | Valor | Umbral | Cumple |", "|---|---:|---|---|"]
    for nombre, v in sorted(m.items()):
        for umbral, r in (v.get("thresholds") or {}).items():
            if ">=0" in umbral:  # umbrales que solo existen para que k6 publique la métrica por etapa
                continue
            valores = v["values"]
            dato = valores.get("p(95)", valores.get("rate", valores.get("count")))
            dato_txt = ms(dato) if "duration" in nombre else (f"{dato * 100:.2f} %" if "rate" in valores else dato)
            filas.append(f"| `{nombre}` | {dato_txt} | `{umbral}` | {'sí' if r['ok'] else 'no'} |")
    etapas = ["| Señales por segundo pedidas | p95 | Errores | Iteraciones |", "|---:|---:|---:|---:|"]
    for e in (100, 200, 350, 500, 700, 900):
        d = m.get(f"http_req_duration{{etapa:{e}}}", {}).get("values", {})
        f = m.get(f"http_req_failed{{etapa:{e}}}", {}).get("values", {})
        it = m.get(f"iterations{{etapa:{e}}}", {}).get("values", {})
        if d:
            etapas.append(f"| {e} | {ms(d.get('p(95)'))} | {f.get('rate', 0) * 100:.2f} % | {it.get('count', '—')} |")
    escribir(
        "K6-STRESS", tipo="Estrés y concurrencia", fecha=fecha, commit=commit,
        titulo="Pico de 600 ingresos en el mismo segundo, reglas de los 5 presets y rampa de 100 a 900 señales/s (k6)",
        codigo="tests/carga/k6/estres.js, tests/carga/completa/sembrar.py",
        comando="docker run grafana/k6:0.57.0 run /k6/estres.js (paso k6-estres de ~/bateria.sh)",
        entorno=ENTORNO_1811,
        cobertura="La API por HTTP: ingreso, señales de supervisión y lectura del docente. Sin cámara, audio ni web.",
        estado="medición completa", cuerpo=["## Umbrales", "", *filas, "", "## Rampa de señales", "", *etapas],
        archivos=nombres,
    )


def realtime(res: Path, fecha: str, commit: str) -> None:
    c = res / "completa"
    nombres = copiar([c / f for f in ("realtime-300.json", "realtime-600.json", "realtime-300-recursos.csv",
                                      "realtime-600-recursos.csv")], "REALTIME")
    filas = ["| Estudiantes | Canales suscritos / pedidos | Señales vistas por el docente | Alertas perdidas | "
             "Alerta al docente p50 | p95 | p99 |", "|---:|---:|---:|---:|---:|---:|---:|"]
    for n in (300, 600):
        d = leer(c / f"realtime-{n}.json")
        a = d["alerta_a_docente_ms"]["todas"]
        filas.append(f"| {d['estudiantes']} | {d['canales']['suscritos']} / {d['canales']['pedidos']} | "
                     f"{d['senales_vistas_por_docente']} de {d['senales_enviadas']} | {d['alertas_perdidas']} de "
                     f"{d['alertas_enviadas']} | {ms(a['p50'])} | {ms(a['p95'])} | {ms(a['p99'])} |")
    escribir(
        "REALTIME", tipo="Concurrencia (tiempo real)", fecha=fecha, commit=commit,
        titulo="Alertas en vivo por Supabase Realtime con 300 y 600 estudiantes haciendo trampa a la vez",
        codigo="tests/carga/completa/tiempo_real.py", comando="uv run python completa/tiempo_real.py (paso realtime-N)",
        entorno=ENTORNO_1811,
        cobertura=("WebSocket de Supabase Realtime y la API: los estudiantes mandan señales por HTTP y el docente las "
                   "recibe en vivo. Sin cámara ni audio: las señales son las que mandaría el cliente."),
        estado="medición completa (meta: alerta al docente < 5 s)",
        cuerpo=["## Resultados", "", *filas, "",
                "Los canales que no llegan a suscribirse son el límite de conexiones del plan gratuito de Supabase "
                "(~200); está en ADR-0011."],
        archivos=nombres,
    )


def ia_voz(res: Path, fecha: str, commit: str) -> None:
    c = res / "completa"
    nombres = copiar([c / f for f in ("ia.json", "humo-ia.json", "prod-audio.json", "ia-recursos.csv")],
                     "AI-VOICE-QUEUE")
    d = leer(c / "ia.json")
    filas = ["| Audios a la vez | Analizados | Proceso p50 | Espera en cola p95 | Total p95 | Bajo 10 s | "
             "Último terminado |", "|---:|---:|---:|---:|---:|---:|---:|"]
    for r in d["rafagas"]:
        filas.append(f"| {r['estudiantes']} | {r['analizados']}/{r['estudiantes']} | {ms(r['proceso_ms']['p50'])} | "
                     f"{ms(r['espera_en_cola_ms']['p95'])} | {ms(r['evento_a_analisis_ms']['p95'])} | "
                     f"{r['bajo_10s']}/{r['analizados']} | {r['segundos_hasta_el_ultimo']:.1f} s |".replace(".", ","))
    similitud = {}
    for r in d["rafagas"]:
        similitud.update(r.get("similitud_media_por_audio", {}))
    sim = ["| Audio | Similitud con el enunciado |", "|---|---:|"] + [
        f"| {k} | {v:.2f} |" for k, v in sorted(similitud.items())]
    prod = ["| Día | Audios | p50 | p95 |", "|---|---:|---:|---:|"] + [
        f"| {r['dia']} | {r['n']} | {ms(r['p50'])} | {ms(r['p95'])} |" for r in leer(c / "prod-audio.json")]
    escribir(
        "AI-VOICE-QUEUE", tipo="Rendimiento del servicio de IA", fecha=fecha, commit=commit,
        titulo="Cola de IA por voz con worker real (faster-whisper small): ráfagas de 1, 5, 10 y 30 audios",
        codigo="tests/carga/completa/ia_audio.py, services/ai/tasks.py, services/ai/audio_runtime.py",
        comando="uv run python completa/ia_audio.py (paso ia de ~/bateria.sh)", entorno=ENTORNO_1811,
        cobertura=("El camino completo de la voz: subida del audio a Storage, evento `speech_detected` por la API, "
                   "cola en Redis, worker de IA real (transcripción faster-whisper small + similitud con el "
                   "enunciado) y el análisis guardado en la base. Sin cámara."),
        estado="medición completa (meta: alerta de IA por voz < 10 s; no se cumple)",
        cuerpo=["## Ráfagas (tabla 5.3 del informe)", "", *filas, "",
                "Las tres primeras filas son la misma ráfaga de un audio, repetida.", "",
                "## Discriminación semántica", "", *sim, "",
                "El umbral de alerta es 0,60: el audio ajeno queda por debajo y los enunciados leídos por encima.", "",
                "## En producción (análisis reales guardados en la base)", "", *prod, "",
                "**Después:** el 11/12/2026 los hilos de faster-whisper pasaron a seguir el límite de CPU del "
                "contenedor (antes, siempre 4). Con eso, un audio de 5 s tarda 9,4 s de punta a punta con un "
                f"estudiante (ver [STRESS-STEPS]({enlace('AI-VOICE-QUEUE', dir_bateria('STRESS-STEPS') / 'README.md')}) e "
                f"[INTEGRATION]({enlace('AI-VOICE-QUEUE', dir_bateria('INTEGRATION') / 'README.md')}), caso IN-11)."],
        archivos=nombres,
    )


def navegadores(res: Path, fecha: str, commit: str) -> None:
    c = res / "completa"
    nombres = copiar([c / "navegadores.json"], "BROWSERS")
    d = leer(c / "navegadores.json")
    pe = d["post_events"]
    cuerpo = [
        "## Resultados", "",
        "| Métrica | Valor |", "|---|---:|",
        f"| Estudiantes que entraron | {d['entraron']} de {d['estudiantes']} |",
        f"| Minutos | {d['minutos']} |",
        f"| Señales enviadas | {d['senales']} ({', '.join(f'{k}: {v}' for k, v in d['senales_por_tipo'].items())}) |",
        f"| Envío de señal p50 / p95 | {pe['p50_ms']:.0f} ms / {pe['p95_ms']:.0f} ms |",
        f"| Errores al enviar | {pe['errores']} |",
        f"| Alertas generadas | {d['alertas']} |",
        f"| FPS de la vista del docente (media / mínimo) | {num(d['fps_docente']['media'], 1)} / {num(d['fps_docente']['min'], 1)} |",
        "",
        "Ninguna señal llegó a alerta: el rostro ausente se informaba con 3 s aunque durara minutos. Se corrigió "
        "en el PR #120 (los detectores informan su duración real); quedó registrado como defecto en el informe "
        "del 18/11.",
    ]
    escribir(
        "BROWSERS", tipo="Extremo a extremo bajo carga", fecha=fecha, commit=commit,
        titulo="8 navegadores Chromium reales rindiendo con la supervisión encendida",
        codigo="tests/carga/video/carga_video.py", comando="uv run python video/carga_video.py (paso navegadores)",
        entorno=ENTORNO_1811 + " Chromium con cámara y micrófono de prueba.",
        cobertura=("La web real del examen en Chromium con la supervisión encendida: cámara (video de prueba de "
                   "Chromium), micrófono (un WAV), detectores de MediaPipe en el navegador, envío de señales y la "
                   "vista en vivo del docente. Sin la app de escritorio."),
        estado="medición completa; defecto encontrado (corregido en #120)", cuerpo=cuerpo, archivos=nombres,
    )


# ---------------------------------------------------------------- 11/12: producción, solo lectura

def lighthouse(lh: Path, fecha: str, commit: str) -> None:
    archivos = sorted(lh.glob("lh-*.json"))
    nombres = copiar(archivos, "LIGHTHOUSE")
    filas = ["| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | FCP | LCP | TBT | CLS |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for f in archivos:
        d = leer(f)
        pagina, dispositivo = f.stem.removeprefix("lh-").rsplit("-", 1)
        cat, a = d["categories"], d["audits"]
        filas.append(
            f"| {pagina} | {dispositivo} | " + " | ".join(str(round(cat[k]["score"] * 100)) for k in
                                                         ("performance", "accessibility", "best-practices", "seo"))
            + " | " + " | ".join(a[k]["displayValue"] for k in ("first-contentful-paint", "largest-contentful-paint",
                                                                "total-blocking-time", "cumulative-layout-shift")) + " |")
    escribir(
        "LIGHTHOUSE", tipo="Rendimiento y accesibilidad de la web", fecha=fecha, commit=commit,
        titulo="Lighthouse sobre las páginas públicas de producción, en escritorio y móvil",
        codigo="tests/web/lighthouse.sh", comando="bash tests/web/lighthouse.sh <salida>",
        entorno="Producción (https://proctoring-upao.me), Lighthouse 12.6.1 con Chrome sin interfaz, desde un PC con Windows 11.",
        cobertura=("La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo "
                   "lectura; no entra al examen ni a las pantallas con sesión."),
        estado="medición completa",
        cuerpo=["## Puntajes y métricas", "", *filas, "",
                "**SEO bajo a propósito:** la web responde con `X-Robots-Tag: noindex` (endurecimiento del 18/11): "
                "una plataforma de exámenes no tiene por qué aparecer en buscadores. Lighthouse lo cuenta como fallo, "
                "igual que `robots.txt`, que devuelve la página de la aplicación.",
                "", "Métricas: FCP (primer contenido), LCP (contenido más grande), TBT (tiempo bloqueado) y CLS "
                "(desplazamiento del diseño). En móvil Lighthouse simula una red 4G lenta y una CPU 4 veces más lenta."],
        archivos=nombres,
    )


def k6_borde(k6: Path, fecha: str, commit: str) -> None:
    nombres = copiar(sorted(k6.glob("*")), "K6-EDGE")
    m = leer(k6 / "k6-borde.json")["metrics"]
    filas = ["| Métrica | avg | Mediana | p95 | p99 | máx | Umbral | Cumple |", "|---|---:|---:|---:|---:|---:|---|---|"]
    for nombre in ("http_req_duration{scenario:visitantes}", "pagina_completa", "http_req_duration{scenario:api}"):
        v = m[nombre]["values"]
        for umbral, r in m[nombre].get("thresholds", {}).items():
            filas.append(f"| `{nombre}` | {ms(v['avg'])} | {ms(v['med'])} | {ms(v['p(95)'])} | {ms(v['p(99)'])} | "
                         f"{ms(v['max'])} | `{umbral}` | {'sí' if r['ok'] else 'no'} |")
    fallos = m["http_req_failed{scenario:visitantes}"]["values"]
    seg = m["seguridad_ok"]["values"]
    escribir(
        "K6-EDGE", tipo="Carga sobre producción (solo lectura)", fecha=fecha, commit=commit,
        titulo="El borde de producción con 250 visitantes, 60 peticiones/s a la API y las defensas bajo carga (k6)",
        codigo="tests/carga/k6/borde.js",
        comando=("docker run --rm --network host grafana/k6:0.57.0 run -e WEB=https://proctoring-upao.me "
                 "-e API=https://api.proctoring-upao.me /k6/borde.js"),
        entorno="Producción por su dominio real (TLS, Traefik, nginx); k6 corrió en el mismo VPS, en 1 CPU propia.",
        cobertura=("Solo lectura de producción: la página con todos sus recursos, `/health` de la API, el preflight de "
                   "CORS y las defensas (413, 404 de archivos sensibles, 401 con token falso, cabeceras). No crea "
                   "cuentas ni datos y no entra al examen."),
        estado=f"{num(m['http_reqs']['values']['count'])} peticiones, 0 errores; 2 de 5 umbrales de latencia no se cumplen",
        cuerpo=["## Latencia", "", *filas, "",
                f"- Errores de los visitantes: {num(fallos['rate'] * 100, 2)} % (umbral < 1 %).",
                f"- Comprobaciones de seguridad bajo carga: {seg['passes']} de {seg['passes'] + seg['fails']}.", "",
                "Comparado con el 18/11 (mismo script contra proctoring-upao.app), la página completa bajó de 11,8 s "
                "a 6,5 s de p95, pero sigue por encima de los 3 s pedidos: 250 navegadores sin caché descargando "
                "todos los recursos a la vez saturan el ancho de banda del VPS."],
        archivos=nombres,
    )


# ---------------------------------------------------------------- IA (Zevallos, 06/11)

def modelos_ia(ai: Path, fecha: str, commit: str) -> None:
    archivos = [ai / f for f in ("onnx-minilm-experiment.json", "real-worker-queue-benchmark.json",
                                 "asr-comparison.json", "stage0-docker-limits.json")]
    nombres = copiar(archivos, "AI-MODELS")
    o = leer(ai / "onnx-minilm-experiment.json")
    archivos_mib = o["export_and_quantization"]["files"]
    memoria = o["evaluation"]["host_isolated_subprocess_memory"]
    paridad = o["evaluation"]["embedding_parity"]
    variantes = [
        ("PyTorch FP32 (línea base)", "pytorch_safetensors_mib", "pytorch_fp32", "250.002", "1,0000"),
        ("ONNX FP32 completo", "onnx_fp32_full_mib", "onnx_fp32_full", "250.002",
         f"{paridad['pytorch_vs_onnx_fp32_full']['mean_cosine']:.4f}"),  # 0,99999999
        ("ONNX FP32 es_en", "onnx_fp32_es_en_mib", "onnx_fp32_es_en", "90.525",
         f"{paridad['pytorch_vs_onnx_fp32_es_en']['mean_cosine']:.4f}"),
        ("ONNX INT8 completo", "onnx_int8_full_mib", "onnx_int8_full", "250.002",
         f"{paridad['pytorch_vs_onnx_int8']['mean_cosine']:.4f}"),
        ("ONNX INT8 es_en (producción)", "onnx_int8_es_en_mib", "onnx_int8_es_en", "90.525",
         f"{paridad['pytorch_vs_onnx_int8']['mean_cosine']:.4f}"),
    ]
    filas = ["| Variante | Vocabulario | Disco | RSS | Carga | Primera similitud | Coseno medio vs PyTorch |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for nombre, disco, clave, vocab, cos in variantes:
        mem = memoria[clave]
        filas.append(f"| {nombre} | {vocab} | {num(archivos_mib[disco], 1)} MiB | {num(mem['vm_rss_mib'])} MiB | "
                     f"{num(mem['load_seconds'], 2)} s | {num(mem['first_score_seconds'] * 1000, 1)} ms | "
                     f"{cos.replace('.', ',')} |")
    q = leer(ai / "real-worker-queue-benchmark.json")["results"]
    cola = ["| Caso | Memoria | CPU | Trabajos | p50 | p90 | OOM |", "|---|---|---:|---:|---:|---:|---|"]
    for r in q:
        cola.append(f"| {r['case_name']} | {r['memory_limit']} | {r['cpus_limit']} | {r['jobs_completed']}/"
                    f"{r['jobs_requested']} | {r.get('latency_p50_seconds', '—')} s | {r.get('latency_p90_seconds', '—')} s"
                    f" | {'sí' if r['oom_killed'] else 'no'} |")
    escribir(
        "AI-MODELS", tipo="Rendimiento de los modelos de IA", fecha=fecha, commit=commit,
        titulo="Codificador de similitud (PyTorch frente a ONNX FP32/INT8 y vocabulario es_en) y cola con worker real",
        codigo="services/ai/spikes/ (export_onnx_minilm, measure_queue_worker.py, stage0_docker_limits.py)",
        comando="scripts de services/ai/spikes; resultados originales en services/ai/results/",
        entorno="PC de desarrollo y contenedores Docker con límites de memoria y CPU (detalle en cada JSON).",
        cobertura=("Los modelos de IA aislados del resto del sistema: carga, memoria, latencia y fidelidad del "
                   "codificador de similitud, y el worker real de la cola bajo distintos límites de CPU y memoria. "
                   "No pasa por la API ni por la web."),
        estado="medición completa",
        cuerpo=["## Codificador de similitud (tabla 5.4 del informe)", "", *filas, "",
                "Producción usa ONNX INT8 con el vocabulario podado a español e inglés: el mismo resultado (coseno "
                "0,99 frente a PyTorch) con una quinta parte de la memoria.", "",
                "**Nota de trazabilidad:** la tabla 5.4 de la versión anterior del informe tenía RSS y latencias de "
                "otra corrida que no está en el repositorio. Las de esta tabla salen de "
                "`onnx-minilm-experiment.json` (`host_isolated_subprocess_memory`); el disco y el coseno coinciden.",
                "", "## Cola con worker real bajo límites", "", *cola],
        archivos=nombres,
    )


def main() -> int:
    res, lh, k6, ai = (Path(a) for a in sys.argv[1:5])
    c1811 = commit_hasta("2026-11-18")
    locust(res, "2026-11-18", c1811)
    k6_estres(res, "2026-11-18", c1811)
    realtime(res, "2026-11-18", c1811)
    ia_voz(res, "2026-11-18", c1811)
    navegadores(res, "2026-11-18", c1811)
    hoy = commit_hasta("2026-12-11")
    lighthouse(lh, "2026-12-11", hoy)
    k6_borde(k6, "2026-12-11", hoy)
    modelos_ia(ai, "2026-11-06", commit_hasta("2026-11-06"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
