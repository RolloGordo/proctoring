"""Estrés escalonado con todos los servicios encendidos (pedido de la semana 14).

    uv run --with scikit-image python escalones.py --salida ../../docs/evidence/STRESS-STEPS \
        --pasos 1,5,10,30,50,100,300 --minutos 3

En cada escalón entran N estudiantes **nuevos** a un examen con supervisión
estricta (todos los módulos) y, durante `--minutos`, el sistema recibe a la vez
todo lo que produce un examen real:

- **HTTP** (Locust, perfil «infracciones»): ingreso con código, sala de espera,
  preguntas, respuestas, señales de todos los módulos cada 2-6 s, entrega, y un
  docente que admite, mira alertas, señales y semáforo cada 2 s.
- **Cámara:** cada estudiante registra su foto de referencia y pide la
  verificación facial al entrar (worker de IA, InsightFace); después sube una
  captura JPEG cada `--captura-cada` segundos, directo a Storage con URL firmada.
- **Micrófono:** cada estudiante habla una vez por escalón: sube un WAV con el
  enunciado leído y la IA lo transcribe (faster-whisper) y lo compara con la
  pregunta.
- **Recursos:** CPU y memoria de cada contenedor (`recursos.py`) y del VPS entero
  (`/proc`), cada 2 s.

Al final escribe en `--salida`:

    metrics.json          todas las cifras, por escalón
    report.md             la lectura: capacidad, umbral para escalar, ancho de banda
    step-<N>.html         informe de Locust de cada escalón
    step-<N>_stats.csv    (y _stats_history, _failures) CSV de Locust
    step-<N>-resources.csv  CPU/memoria por contenedor
    step-<N>-host.csv     CPU/memoria del VPS
    step-<N>-ai.json      latencias de rostro, capturas y audio, caso a caso

Se apoya en el entorno aislado (`tests/carga/README.md`): Supabase local, réplicas
de la API detrás de nginx, Redis y los workers de IA de producción.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI / "completa"))
from ia_audio import hablar, local  # noqa: E402
from preparar import API, AUTH_LOCAL, DATOS, estado_supabase  # noqa: E402
from sembrar import sembrar  # noqa: E402

#: Presupuestos (los mismos del objetivo SMART y de ADR-0011).
P95_HTTP_MS = 500
ERRORES_MAX = 0.01
AUDIO_P95_MS = 10_000
ROSTRO_P90_MS = 500
#: Lo que se deja libre del VPS antes de decir «hay que escalar».
CPU_UTIL_MAX = 0.80
MEM_UTIL_MAX = 0.85


# --------------------------------------------------------------------------- utilidades


def cuantiles(v: list[float]) -> dict[str, Any]:
    if not v:
        return {"n": 0}
    v = sorted(v)

    def q(x: float) -> float:
        return v[min(len(v) - 1, int(x * len(v)))]

    return {"n": len(v), "p50": round(q(0.5)), "p90": round(q(0.9)), "p95": round(q(0.95)), "max": round(v[-1]), "media": round(statistics.fmean(v))}


def imagenes(ruta: str | None) -> tuple[bytes, bytes]:
    """Foto de referencia y captura (la misma cara, otro encuadre), en JPEG.

    Por defecto, la foto de prueba de dominio público de scikit-image
    (`astronaut`, NASA): una cara real y nítida, para que el modelo trabaje igual
    que con un estudiante.
    """
    from PIL import Image

    if ruta:
        base = Image.open(ruta).convert("RGB")
    else:
        from skimage import data

        base = Image.fromarray(data.astronaut())

    def jpeg(img: Image.Image) -> bytes:
        b = io.BytesIO()
        img.save(b, "JPEG", quality=85)
        return b.getvalue()

    ancho, alto = base.size
    captura = base.crop((ancho // 16, alto // 16, ancho - ancho // 16, alto - alto // 16)).resize((480, 480))
    return jpeg(base.resize((480, 480))), jpeg(captura)


class Host(threading.Thread):
    """CPU y memoria del VPS entero (no solo de los contenedores), cada 2 s."""

    def __init__(self, destino: Path) -> None:
        super().__init__(daemon=True)
        self.destino, self.filas, self.parar = destino, [], threading.Event()
        self.nucleos = os.cpu_count() or 1

    @staticmethod
    def _cpu() -> tuple[int, int]:
        partes = [int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:]]
        return partes[3] + partes[4], sum(partes)  # idle + iowait, total

    @staticmethod
    def _mem() -> tuple[float, float]:
        d = {l.split(":")[0]: int(l.split()[1]) for l in Path("/proc/meminfo").read_text().splitlines()}
        return (d["MemTotal"] - d["MemAvailable"]) / 1024, d["MemTotal"] / 1024

    def run(self) -> None:
        inicio, (i0, t0) = time.time(), self._cpu()
        while not self.parar.wait(2):
            i1, t1 = self._cpu()
            usada, total = self._mem()
            cpu = 100 * (1 - (i1 - i0) / max(1, t1 - t0))
            i0, t0 = i1, t1
            self.filas.append({"t": round(time.time() - inicio, 1), "cpu_pct": round(cpu, 1), "mem_usada_mib": round(usada), "mem_total_mib": round(total)})
        with self.destino.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["t", "cpu_pct", "mem_usada_mib", "mem_total_mib"])
            w.writeheader()
            w.writerows(self.filas)


# --------------------------------------------------------------------------- cargas de IA


class Camara:
    """Verificación facial al entrar y capturas periódicas, por estudiante."""

    def __init__(self, servicio: dict[str, str], referencia: bytes, captura: bytes, cada_s: float) -> None:
        self.servicio, self.referencia, self.captura, self.cada_s = servicio, referencia, captura, cada_s
        self.rostro: list[dict[str, Any]] = []
        self.capturas: list[dict[str, Any]] = []
        self._lock = threading.Lock()

    def _subir(self, api: httpx.Client, a: dict[str, Any], sid: str, kind: str, cuerpo: bytes, evento: str | None) -> str:
        pedido: dict[str, Any] = {"session_id": sid, "student_id": a["id"], "kind": kind, "extension": "jpg"}
        if evento:
            pedido["event_type"] = evento
        u = api.post("/evidence/upload-url", json=pedido)
        u.raise_for_status()
        permiso = u.json()
        httpx.put(local(permiso["url"]), content=cuerpo, headers={"Content-Type": "image/jpeg"}, timeout=60).raise_for_status()
        return str(permiso["path"])

    def estudiante(self, a: dict[str, Any], sid: str, pregunta: str, hasta: float) -> None:
        h = {"Authorization": f"Bearer {a['token']}"}
        with httpx.Client(base_url=API, headers=h, timeout=60) as api:
            # Locust hace el ingreso; aquí se espera a estar matriculado.
            for _ in range(60):
                if api.get(f"/exam/{sid}/me").status_code == 200:
                    break
                time.sleep(1)
            try:
                ref = self._subir(api, a, sid, "reference_face", self.referencia, None)
                api.post("/me/reference-face", json={"storage_path": ref}).raise_for_status()
                cap = self._subir(api, a, sid, "image", self.captura, "identity_check")
                t0 = time.time()
                r = api.post(f"/exam/{sid}/identity/check", json={"capture_path": cap})
                fila = {"estudiante": a["id"], "http": r.status_code, "pedido": t0}
                if r.status_code < 300:
                    fila.update(self._esperar_rostro(sid, a["id"], t0))
            except httpx.HTTPError as e:
                fila = {"estudiante": a["id"], "error": str(e)[:200]}
            with self._lock:
                self.rostro.append(fila)
            while time.time() + self.cada_s < hasta:
                time.sleep(self.cada_s)
                t0 = time.time()
                try:
                    ruta = self._subir(api, a, sid, "image", self.captura, "gaze_away")
                    api.post("/events", json={"session_id": sid, "student_id": a["id"], "event_type": "gaze_away", "started_at": datetime.now(UTC).isoformat(), "duration_ms": 4000, "question_id": pregunta, "metadata": {"carga": "escalones"}, "evidence_path": ruta}).raise_for_status()
                    fila = {"ms": (time.time() - t0) * 1000, "bytes": len(self.captura)}
                except httpx.HTTPError as e:
                    fila = {"error": str(e)[:200]}
                with self._lock:
                    self.capturas.append(fila)

    def _esperar_rostro(self, sid: str, estudiante: str, t0: float) -> dict[str, Any]:
        with httpx.Client(base_url=AUTH_LOCAL, headers=self.servicio, timeout=30) as db:
            while time.time() - t0 < 300:
                r = db.get("/rest/v1/events", params={"session_id": f"eq.{sid}", "student_id": f"eq.{estudiante}", "event_type": "eq.identity_check", "select": "metadata", "limit": "1"})
                if r.is_success and r.json():
                    m = r.json()[0]["metadata"] or {}
                    return {"resultado": m.get("result"), "similitud": m.get("similarity"), "modelo_ms": m.get("latency_ms"), "total_ms": round((time.time() - t0) * 1000)}
                time.sleep(0.5)
        return {"resultado": "sin respuesta en 300 s"}


class Microfono:
    """Cada estudiante habla una vez, repartidos a lo largo del escalón."""

    def __init__(self, servicio: dict[str, str], wav: bytes) -> None:
        self.servicio, self.wav = servicio, wav
        self.audios: list[dict[str, Any]] = []
        self._lock = threading.Lock()

    def estudiante(self, a: dict[str, Any], pregunta: dict[str, Any], espera: float) -> None:
        time.sleep(espera)
        try:
            enviado = hablar(a, self.wav, pregunta)
        except httpx.HTTPError as e:
            with self._lock:
                self.audios.append({"error": str(e)[:200]})
            return
        with self._lock:
            self.audios.append(enviado)

    def vigilar(self, fin_envios: threading.Event, limite_s: float) -> None:
        """Mira cada 0,5 s qué análisis ya están, **mientras** dura la carga.

        Así el tiempo evento→análisis es el real; mirarlo solo al final del
        escalón le sumaba lo que quedaba de escalón.
        """
        tope: float | None = None
        with httpx.Client(base_url=AUTH_LOCAL, headers=self.servicio, timeout=30) as db:
            while True:
                with self._lock:
                    pendientes = {e["id"]: e for e in self.audios if "id" in e and "e2e_ms" not in e}
                if fin_envios.is_set():
                    tope = tope or time.time() + limite_s
                    if not pendientes or time.time() > tope:
                        return
                ids = list(pendientes)
                for i in range(0, len(ids), 100):
                    r = db.get("/rest/v1/audio_analyses", params={"event_id": f"in.({','.join(ids[i : i + 100])})", "select": "event_id,similarity,processing_ms"})
                    ahora = time.time()
                    for f in r.json() if r.is_success else []:
                        e = pendientes.get(f["event_id"])
                        if e:
                            e.update({"e2e_ms": (ahora - e["t_evento"]) * 1000, "proceso_ms": f["processing_ms"], "similitud": f["similarity"]})
                time.sleep(0.5)


# --------------------------------------------------------------------------- un escalón


def escalon(n: int, a: argparse.Namespace, salida: Path, imgs: tuple[bytes, bytes], wav: bytes) -> dict[str, Any]:
    print(f"\n=== Escalón: {n} estudiantes ===", flush=True)
    sembrar(["strict"], n, "escenario.json")
    esc = json.loads((DATOS / "escenario.json").read_text(encoding="utf-8"))
    examen = esc["examenes"][0]
    s = estado_supabase()
    servicio = {"apikey": s["SERVICE_ROLE_KEY"], "Authorization": f"Bearer {s['SERVICE_ROLE_KEY']}"}
    with httpx.Client(base_url=API, timeout=30, headers={"Authorization": f"Bearer {examen['docente_token']}"}) as api:
        preguntas = api.get(f"/sessions/{examen['id']}/questions").json()
    numerica = next(p for p in preguntas if p["question_type"] == "numeric")
    alumnos = [{**e, "sid": examen["id"]} for e in examen["estudiantes"]]

    segundos = int(a.minutos * 60)
    nombre = f"step-{n}"
    host = Host(salida / f"{nombre}-host.csv")
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "PERFIL": "infracciones", "EXAMEN_SEGUNDOS": str(max(30, segundos - 60)), "MARGEN_ENTREGA_SEGUNDOS": "20"}
    muestreo = subprocess.Popen([sys.executable, "recursos.py", str(salida / f"{nombre}-resources.csv")], cwd=AQUI, env=entorno, stdout=subprocess.DEVNULL)
    host.start()
    locust: subprocess.Popen[bytes] | None = None
    try:
        camara = Camara(servicio, *imgs, cada_s=a.captura_cada)
        microfono = Microfono(servicio, wav)
        inicio = time.time()
        hasta = inicio + segundos
        locust = subprocess.Popen(
            ["locust", "-f", "locustfile.py", "--headless", "-H", "http://localhost:8080", "-u", str(n + 1), "-r", str(min(n + 1, 50)), "-t", f"{segundos}s", "--only-summary", "--csv", str(salida / nombre), "--html", str(salida / f"{nombre}.html")],
            cwd=AQUI, env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        fin_envios = threading.Event()
        vigia = threading.Thread(target=microfono.vigilar, args=(fin_envios, a.espera_ia), daemon=True)
        vigia.start()
        with ThreadPoolExecutor(max_workers=min(64, 2 * n + 2)) as hilos:
            for i, al in enumerate(alumnos):
                hilos.submit(camara.estudiante, al, examen["id"], numerica["id"], hasta)
                hilos.submit(microfono.estudiante, al, numerica, 20 + (segundos - 60) * i / max(1, n))
            codigo_locust = locust.wait()
        fin_envios.set()
        vigia.join()
        duracion = time.time() - inicio
    finally:
        # Si el escalón falla, que no queden el muestreo ni Locust corriendo:
        # un muestreo huérfano sigue escribiendo CSV y gastando CPU durante horas.
        if locust is not None and locust.poll() is None:
            locust.kill()
        muestreo.terminate()
        try:
            muestreo.wait(timeout=15)
        except subprocess.TimeoutExpired:
            muestreo.kill()
        host.parar.set()
        host.join()

    (salida / f"{nombre}-ai.json").write_text(json.dumps({"rostro": camara.rostro, "capturas": camara.capturas, "audio": microfono.audios}, indent=1, default=str), encoding="utf-8")
    return medir(n, salida, nombre, camara, microfono, host, codigo_locust, duracion)


def medir(n: int, salida: Path, nombre: str, camara: Camara, micro: Microfono, host: Host, codigo_locust: int, duracion: float) -> dict[str, Any]:
    with (salida / f"{nombre}_stats.csv").open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    agregado = next(r for r in filas if r["Name"] == "Aggregated")
    peticiones = int(agregado["Request Count"])
    errores = int(agregado["Failure Count"])
    bytes_http = sum(float(r["Average Content Size"] or 0) * int(r["Request Count"]) for r in filas if r["Name"] != "Aggregated")
    peor = max((r for r in filas if r["Name"] != "Aggregated" and int(r["Request Count"]) >= 5), key=lambda r: float(r["95%"] or 0), default=agregado)

    por_grupo: dict[str, dict[str, float]] = {}
    with (salida / f"{nombre}-resources.csv").open(encoding="utf-8") as f:
        instantes: dict[tuple[str, str], list[dict[str, str]]] = {}
        for r in csv.DictReader(f):
            instantes.setdefault((r["grupo"], r["t"]), []).append(r)
    for (g, _), rs in instantes.items():
        d = por_grupo.setdefault(g, {"cpu_max_pct": 0.0, "mem_max_mib": 0.0})
        d["cpu_max_pct"] = max(d["cpu_max_pct"], sum(float(x["cpu_pct"]) for x in rs))
        d["mem_max_mib"] = max(d["mem_max_mib"], sum(float(x["mem_mib"]) for x in rs))

    rostro_ok = [r for r in camara.rostro if r.get("resultado") == "match"]
    capturas_ok = [c for c in camara.capturas if "ms" in c]
    audios = [x for x in micro.audios if "e2e_ms" in x]
    bytes_subidos = sum(c["bytes"] for c in capturas_ok) + len(micro.wav) * len([x for x in micro.audios if "id" in x]) + len(camara.referencia + camara.captura) * len(camara.rostro)
    cpu = [f["cpu_pct"] for f in host.filas]
    mem = [f["mem_usada_mib"] for f in host.filas]
    return {
        "estudiantes": n,
        "duracion_s": round(duracion),
        "locust_codigo": codigo_locust,
        "http": {
            "peticiones": peticiones, "errores": errores, "tasa_error": round(errores / max(1, peticiones), 4),
            "rps": round(float(agregado["Requests/s"]), 1), "p50_ms": float(agregado["50%"] or 0), "p95_ms": float(agregado["95%"] or 0), "p99_ms": float(agregado["99%"] or 0),
            "peor_endpoint": {"nombre": peor["Name"], "p95_ms": float(peor["95%"] or 0)},
        },
        "rostro": {"pedidos": len(camara.rostro), "verificados": len(rostro_ok), "modelo_ms": cuantiles([float(r["modelo_ms"]) for r in camara.rostro if r.get("modelo_ms") is not None]), "total_ms": cuantiles([float(r["total_ms"]) for r in camara.rostro if "total_ms" in r]), "resultados": sorted({str(r.get("resultado", r.get("error", "?")))[:60] for r in camara.rostro})},
        "capturas": {"subidas": len(capturas_ok), "fallidas": len(camara.capturas) - len(capturas_ok), "ms": cuantiles([c["ms"] for c in capturas_ok])},
        "audio": {"enviados": len([x for x in micro.audios if "id" in x]), "analizados": len(audios), "e2e_ms": cuantiles([x["e2e_ms"] for x in audios]), "proceso_ms": cuantiles([float(x["proceso_ms"]) for x in audios if x.get("proceso_ms") is not None]), "bajo_10s": sum(1 for x in audios if x["e2e_ms"] < 10_000), "con_similitud": sum(1 for x in audios if x.get("similitud") is not None)},
        "ancho_de_banda": {"bajada_http_mb": round(bytes_http / 1e6, 2), "subida_storage_mb": round(bytes_subidos / 1e6, 2), "mbps_medio": round(8 * (bytes_http + bytes_subidos) / 1e6 / max(1, duracion), 3), "kbps_por_estudiante": round(8 * (bytes_http + bytes_subidos) / 1e3 / max(1, duracion) / n, 1)},
        "host": {"nucleos": host.nucleos, "cpu_media_pct": round(statistics.fmean(cpu), 1) if cpu else None, "cpu_max_pct": max(cpu, default=None), "mem_max_mib": max(mem, default=None), "mem_total_mib": host.filas[0]["mem_total_mib"] if host.filas else None},
        "contenedores": por_grupo,
    }


# --------------------------------------------------------------------------- lectura


def ajuste(xs: list[float], ys: list[float]) -> tuple[float, float]:
    """Recta por mínimos cuadrados: y = a + b·x."""
    if len(xs) < 2:
        return (ys[0] if ys else 0.0), 0.0
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / max(1e-9, sum((x - mx) ** 2 for x in xs))
    return my - b * mx, b


def capacidad(pasos: list[dict[str, Any]]) -> dict[str, Any]:
    ns = [float(p["estudiantes"]) for p in pasos]
    mem_total = float(pasos[0]["host"]["mem_total_mib"] or 0)
    a_mem, b_mem = ajuste(ns, [float(p["host"]["mem_max_mib"] or 0) for p in pasos])
    a_cpu, b_cpu = ajuste(ns, [float(p["host"]["cpu_max_pct"] or 0) for p in pasos])
    por_mem = (MEM_UTIL_MAX * mem_total - a_mem) / b_mem if b_mem > 0 else None
    por_cpu = (CPU_UTIL_MAX * 100 - a_cpu) / b_cpu if b_cpu > 0 else None

    def cumple(p: dict[str, Any]) -> list[str]:
        fallas = []
        if p["http"]["p95_ms"] > P95_HTTP_MS:
            fallas.append(f"p95 HTTP {p['http']['p95_ms']:.0f} ms > {P95_HTTP_MS}")
        if p["http"]["tasa_error"] > ERRORES_MAX:
            fallas.append(f"errores {100 * p['http']['tasa_error']:.1f} % > {100 * ERRORES_MAX:.0f} %")
        if p["audio"]["e2e_ms"].get("p95", 0) > AUDIO_P95_MS or p["audio"]["analizados"] < p["audio"]["enviados"]:
            fallas.append(f"audio p95 {p['audio']['e2e_ms'].get('p95', '—')} ms, {p['audio']['analizados']}/{p['audio']['enviados']} analizados")
        if p["audio"].get("con_similitud", p["audio"]["analizados"]) < p["audio"]["analizados"]:
            # Un análisis sin similitud no sirve para detectar la consulta a IA:
            # pasa si la imagen del worker no trae el modelo (perfil equivocado).
            fallas.append(f"audio sin similitud en {p['audio']['analizados'] - p['audio']['con_similitud']} análisis")
        if p["rostro"]["modelo_ms"].get("p90", 0) > ROSTRO_P90_MS:
            fallas.append(f"rostro P90 {p['rostro']['modelo_ms'].get('p90')} ms > {ROSTRO_P90_MS}")
        return fallas

    for p in pasos:
        p["incumple"] = cumple(p)
    ultimo_ok = max((p["estudiantes"] for p in pasos if not p["incumple"]), default=0)
    primero_mal = min((p["estudiantes"] for p in pasos if p["incumple"]), default=None)

    # Por dimensión: si el rostro o la voz ya incumplen con 1 estudiante, el
    # «último escalón que cumple todo» es 0 y no dice cuándo escalar la API.
    def umbral(palabra: str) -> dict[str, Any]:
        mal = [p["estudiantes"] for p in pasos if any(f.startswith(palabra) for f in p["incumple"])]
        bien = [p["estudiantes"] for p in pasos if p["estudiantes"] < min(mal, default=10**9)]
        return {"ultimo_que_cumple": max(bien, default=0), "primero_que_incumple": min(mal, default=None)}

    por_dimension = {"api": {"p95": umbral("p95 HTTP"), "errores": umbral("errores")}, "rostro": umbral("rostro"), "audio": umbral("audio")}
    return {
        "por_dimension": por_dimension,
        "mem_por_estudiante_mib": round(b_mem, 2), "mem_base_mib": round(a_mem), "cpu_por_estudiante_pct": round(b_cpu, 3), "cpu_base_pct": round(a_cpu, 1),
        "estudiantes_hasta_mem_85": round(por_mem) if por_mem else None, "estudiantes_hasta_cpu_80": round(por_cpu) if por_cpu else None,
        "ultimo_escalon_que_cumple": ultimo_ok, "primer_escalon_que_incumple": primero_mal,
    }


def informe(datos: dict[str, Any]) -> str:
    pasos, cap = datos["pasos"], datos["capacidad"]
    t = [
        "# Estrés escalonado con todos los servicios",
        "",
        f"Corrida del {datos['fecha'][:10]} en el VPS de pruebas ({pasos[0]['host']['nucleos']} vCPU, {pasos[0]['host']['mem_total_mib']} MiB). "
        f"Escalones de {datos['minutos']} min; producción siguió encendida en la misma máquina, así que las cifras del VPS la incluyen.",
        "",
        "## Resultados por escalón",
        "",
        "| Estudiantes | Peticiones | Errores | RPS | p95 HTTP (ms) | Peor endpoint (p95) | Rostro P90 modelo (ms) | Audio p95 evento→análisis (ms) | Audio analizados | CPU VPS máx | RAM VPS máx (MiB) | kbps/estudiante | Cumple |",
        "|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for p in pasos:
        h, au = p["http"], p["audio"]
        t.append(
            f"| {p['estudiantes']} | {h['peticiones']} | {100 * h['tasa_error']:.2f} % | {h['rps']} | {h['p95_ms']:.0f} | {h['peor_endpoint']['nombre']} ({h['peor_endpoint']['p95_ms']:.0f}) | "
            f"{p['rostro']['modelo_ms'].get('p90', '—')} | {au['e2e_ms'].get('p95', '—')} | {au['analizados']}/{au['enviados']} | {p['host']['cpu_max_pct']} % | {p['host']['mem_max_mib']} | "
            f"{p['ancho_de_banda']['kbps_por_estudiante']} | {'sí' if not p['incumple'] else 'no: ' + '; '.join(p['incumple'])} |"
        )
    t += [
        "",
        "## Capacidad y umbral para escalar",
        "",
        f"- Memoria: {cap['mem_base_mib']} MiB de base + **{cap['mem_por_estudiante_mib']} MiB por estudiante** (recta ajustada a los picos). "
        f"Al 85 % de la RAM del VPS: **≈ {cap['estudiantes_hasta_mem_85'] or '—'} estudiantes**.",
        f"- CPU: {cap['cpu_base_pct']} % de base + **{cap['cpu_por_estudiante_pct']} % por estudiante**. Al 80 % de la CPU: **≈ {cap['estudiantes_hasta_cpu_80'] or '—'} estudiantes**.",
        f"- Último escalón que cumple todos los presupuestos: **{cap['ultimo_escalon_que_cumple']}**; primero que incumple: **{cap['primer_escalon_que_incumple'] or 'ninguno'}**.",
        "",
        "Por dimensión (último escalón que cumple → primero que incumple):",
        "",
        *[
            f"- {nombre}: {d['ultimo_que_cumple']} → {d['primero_que_incumple'] or 'ninguno'}"
            for nombre, d in (
                ("API, p95 HTTP", cap["por_dimension"]["api"]["p95"]),
                ("API, tasa de errores", cap["por_dimension"]["api"]["errores"]),
                ("Verificación facial, P90 del modelo", cap["por_dimension"]["rostro"]),
                ("Análisis de voz, p95 evento→análisis", cap["por_dimension"]["audio"]),
            )
        ],
        "",
        f"Presupuestos: p95 HTTP ≤ {P95_HTTP_MS} ms, errores ≤ {100 * ERRORES_MAX:.0f} %, audio p95 ≤ {AUDIO_P95_MS // 1000} s con todos analizados, "
        f"rostro P90 ≤ {ROSTRO_P90_MS} ms (tiempo del modelo). El umbral para escalar en horizontal es el menor de: el primer escalón que incumple, "
        "y los estudiantes a los que se llega al 80 % de CPU o al 85 % de RAM.",
        "",
        "## Contenedores en el escalón más alto",
        "",
        "| Grupo | CPU máx (% de un núcleo, sumando réplicas) | Memoria máx (MiB) |",
        "|---|---:|---:|",
        *[f"| {g} | {v['cpu_max_pct']:.0f} | {v['mem_max_mib']:.0f} |" for g, v in sorted(pasos[-1]["contenedores"].items())],
        "",
        "_Generado por `tests/carga/escalones.py` a partir de `metrics.json`; los CSV y HTML de cada escalón están en esta carpeta._",
        "",
    ]
    return "\n".join(t)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--salida", required=True, type=Path)
    p.add_argument("--pasos", default="1,5,10,30,50,100,300")
    p.add_argument("--minutos", type=float, default=3)
    p.add_argument("--captura-cada", type=float, default=30)
    p.add_argument("--espera-ia", type=float, default=600, help="segundos máximos esperando que la IA termine el audio")
    p.add_argument("--rostro", help="JPEG con una cara (por defecto, la de scikit-image)")
    p.add_argument("--audio", default=str(AQUI / "completa" / "voz" / "enunciado.wav"))
    p.add_argument("--pausa", type=float, default=30, help="segundos entre escalones, para que todo vuelva a reposo")
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    imgs = imagenes(a.rostro)
    wav = Path(a.audio).read_bytes()
    pasos: list[dict[str, Any]] = []
    codigo = 0
    for n in [int(x) for x in a.pasos.split(",")]:
        r = escalon(n, a, a.salida, imgs, wav)
        pasos.append(r)
        print(json.dumps({k: r[k] for k in ("estudiantes", "http", "audio", "host")}, ensure_ascii=False, default=str), flush=True)
        datos = {"fecha": datetime.now(UTC).isoformat(), "minutos": a.minutos, "pasos": pasos, "capacidad": capacidad(pasos)}
        (a.salida / "metrics.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        (a.salida / "report.md").write_text(informe(datos), encoding="utf-8")
        time.sleep(a.pausa)
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
