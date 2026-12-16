"""Eficacia del módulo de IA por voz, tal como está desplegado.

La alerta de consulta a un asistente de IA exige **dos** condiciones
(`AudioAnalysis.is_ai_consultation` en la API): que lo dicho se parezca al enunciado
(similitud ≥ 0,6) y que se detecte una segunda voz sintética (≥ 0,5).

Esta prueba mide las dos cosas que se pueden medir sin grabar a nadie:

1. **La configuración de producción.** Lee las variables de los workers de IA en el
   servidor. Sin `AUDIO_SYNTHETIC_MODE=aasist-experimental` el detector de voz sintética
   no corre, la puntuación queda vacía y la regla nunca da «consulta a IA».
2. **La condición de similitud**, con el modelo de producción (`SIMILARITY_BACKEND` de los
   workers, MiniLM ONNX int8) corrido dentro de un contenedor desechable con la **misma
   imagen** de los workers, sobre transcripciones reales de faster-whisper `small` ya
   guardadas en `tests/ia/corridas/AI-MODELS/corrida-01/asr-comparison.json`:
   - positivos: un integrante lee en voz alta el enunciado (4 preguntas × 5 condiciones:
     normal, voz baja, lejos, baja y lejos, ruido) frente a ese enunciado;
   - negativos: la misma lectura frente a los otros enunciados, y 8 audios de MediaSpeech
     (habla ajena al examen) frente a los 4 enunciados.

Uso: uv run python voz.py --salida <carpeta>   (necesita SSH al servidor)
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import socket
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
ASR = RAIZ / "tests/ia/corridas/AI-MODELS/corrida-01/asr-comparison.json"
UMBRAL_SIMILITUD = 0.6  # DEFAULT_MODULE_SETTINGS[AI_VOICE] en services/api/.../exam_session.py
UMBRAL_SINTETICA = 0.5

PUNTUAR = r"""
import json, os, sys
from audio_runtime import similarity_model, similarity_backend, similarity_onnx_vocab
pares = json.load(sys.stdin)
m = similarity_model()
print(json.dumps({"backend": similarity_backend(), "vocab": similarity_onnx_vocab(),
                  "puntajes": [float(m.score(p["enunciado"], p["transcripcion"])) for p in pares]}))
"""


def ssh(cmd: str, entrada: str | None = None) -> str:
    ip = os.environ.get("PROCTORING_VPS_IP") or socket.gethostbyname("proctoring-upao.me")
    llave = os.path.expanduser("~/.ssh/contabo_proctoring")
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-i", llave, f"ubuntu@{ip}", cmd],
                       input=entrada, capture_output=True, text=True, encoding="utf-8", timeout=900, check=True)
    return r.stdout


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, required=True)
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)

    # 1. Configuración real de los workers (solo las variables que deciden el módulo).
    claves = ("AUDIO_SYNTHETIC_MODE", "ASR_PROVIDER", "ASR_LOCAL_MODEL", "SIMILARITY_BACKEND", "SIMILARITY_ONNX_VOCAB")
    crudo = ssh("for c in $(docker ps -q --filter name=ai-worker); do docker inspect -f "
                "'{{.Config.Image}}|{{range .Config.Env}}{{println .}}{{end}}' $c; echo ===; done")
    workers = []
    for bloque in crudo.split("===")[:-1]:
        imagen, _, env = bloque.strip().partition("|")
        vars_ = dict(l.split("=", 1) for l in env.splitlines() if "=" in l)
        workers.append({"imagen": imagen.split("@")[0], **{k: vars_.get(k) for k in claves}})
    sintetica_activa = all(w.get("AUDIO_SYNTHETIC_MODE") == "aasist-experimental" for w in workers) and bool(workers)

    # 2. Pares de similitud con transcripciones reales de faster-whisper small.
    asr = json.loads(ASR.read_text(encoding="utf-8"))["candidates"]["faster-whisper-small"]["datasets"]
    propios = {r["audio_path"].split("/")[-1]: r for r in
               csv.DictReader((RAIZ / "services/ai/datasets/stage_a_own/manifest.csv").open(encoding="utf-8"))}
    enunciados = sorted({r["reference"] for r in propios.values()})
    pares = []
    for s in asr["stage_a_own"]["samples"]:
        fila = propios[s["audio_file"]]
        for e in enunciados:
            pares.append({"origen": "lectura propia", "condicion": fila["condition"], "audio": s["audio_file"],
                          "positivo": e == fila["reference"], "enunciado": e, "transcripcion": s["transcript"]})
    for s in asr["mediaspeech_es"]["samples"]:
        for e in enunciados:
            pares.append({"origen": "MediaSpeech (habla ajena)", "condicion": "ajena", "audio": s["audio_file"],
                          "positivo": False, "enunciado": e, "transcripcion": s["transcript"]})
    imagen = workers[0]["imagen"] if workers else "ai-worker-rrcohr:latest"
    env = " ".join(f"-e {k}={workers[0][k]}" for k in ("SIMILARITY_BACKEND", "SIMILARITY_ONNX_VOCAB") if workers and workers[0].get(k))
    salida = ssh(f"docker run --rm -i --network none --cpus 1 {env} --entrypoint python {imagen} -c '{PUNTUAR}'",
                 json.dumps(pares, ensure_ascii=False))
    r = json.loads(salida.strip().splitlines()[-1])
    for par, puntaje in zip(pares, r["puntajes"], strict=True):
        par["similitud"] = round(puntaje, 4)
        par["supera_umbral"] = puntaje >= UMBRAL_SIMILITUD
        # La alerta real: similitud Y voz sintética. Sin detector, la segunda nunca se cumple.
        par["alerta_consulta_ia_en_produccion"] = par["supera_umbral"] and sintetica_activa

    def tabla(sub: list[dict]) -> dict:
        vp = sum(1 for x in sub if x["positivo"] and x["supera_umbral"])
        fn = sum(1 for x in sub if x["positivo"] and not x["supera_umbral"])
        fp = sum(1 for x in sub if not x["positivo"] and x["supera_umbral"])
        vn = sum(1 for x in sub if not x["positivo"] and not x["supera_umbral"])
        n = vp + fn + fp + vn
        return {"n": n, "vp": vp, "fn": fn, "fp": fp, "vn": vn, "accuracy": round((vp + vn) / n, 4) if n else None,
                "fpr": round(fp / (fp + vn), 4) if fp + vn else None,
                "sensibilidad": round(vp / (vp + fn), 4) if vp + fn else None}

    # Por condición de grabación: cada lectura frente a su enunciado (positivo) y a los otros tres (negativos).
    por_condicion = {c: tabla([x for x in pares if x["condicion"] == c])
                     for c in sorted({x["condicion"] for x in pares if x["origen"] == "lectura propia"})}
    m = {
        "workers_produccion": workers,
        "detector_voz_sintetica_activo": sintetica_activa,
        "umbrales": {"similitud": UMBRAL_SIMILITUD, "voz_sintetica": UMBRAL_SINTETICA},
        "modelo_similitud": {"imagen": imagen, "backend": r["backend"], "vocab": r["vocab"]},
        "transcripciones": "faster-whisper small (asr-comparison.json, 04/11/2026)",
        "condicion_similitud": tabla(pares),
        "condicion_similitud_por_condicion_de_grabacion": por_condicion,
        "alertas_consulta_ia_posibles_en_produccion": sum(1 for x in pares if x["alerta_consulta_ia_en_produccion"]),
        "lecturas_del_enunciado": sum(1 for x in pares if x["positivo"]),
    }
    (a.salida / "pares.json").write_text(json.dumps(pares, ensure_ascii=False, indent=1), encoding="utf-8")
    (a.salida / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
