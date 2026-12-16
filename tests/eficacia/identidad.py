"""Eficacia de la verificación de identidad con el motor de producción.

Usa el mismo código que corre en el worker de IA (`services/ai/vision/opencv_sface.py`:
YuNet detecta, SFace int8 compara) y el mismo umbral que decide la API
(`DEFAULT_SIMILARITY_THRESHOLD = 0.363` en `services/api/.../domain/identity.py`).

Datos: los 6 000 pares de la vista 2 de LFW (Labeled Faces in the Wild), 3 000 de la
misma persona y 3 000 de personas distintas, en color y sin recortar (250×250). Es un
conjunto público de fotos de prensa; no se guarda en el repositorio (se descarga con
scikit-learn en `tests/eficacia/.datos/`).

Qué se cuenta, por par:
- «coincide» si las dos fotos dan exactamente un rostro y el coseno ≥ umbral;
- «no coincide» si dan un rostro cada una y el coseno < umbral;
- «no concluyente» si alguna no da exactamente un rostro (como en producción, donde el
  docente lo ve aparte y no cuenta como fraude).

Uso: uv run python identidad.py --salida <carpeta>
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "services" / "ai"))

UMBRAL = 0.363  # services/api/src/proctoring_api/domain/identity.py


def umbral_de_la_api() -> float:
    texto = (RAIZ / "services/api/src/proctoring_api/domain/identity.py").read_text(encoding="utf-8")
    for linea in texto.splitlines():
        if linea.startswith("DEFAULT_SIMILARITY_THRESHOLD"):
            return float(linea.split("=")[1])
    raise RuntimeError("No se encontró el umbral en identity.py")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--limite", type=int, default=0, help="solo los primeros N pares (para probar)")
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)

    import cv2
    import numpy as np
    from face_pipeline import FaceInconclusive, cosine_similarity
    from sklearn.datasets import fetch_lfw_pairs
    from vision.opencv_sface import VerificadorOpenCV

    umbral = umbral_de_la_api()
    assert abs(umbral - UMBRAL) < 1e-9, f"el umbral de la API cambió: {umbral}"
    datos = fetch_lfw_pairs(subset="10_folds", color=True, resize=1.0, slice_=None,
                            data_home=str(AQUI / ".datos"), download_if_missing=True)
    pares, etiquetas = datos.pairs, datos.target  # (N, 2, 250, 250, 3) RGB en 0..1 o 0..255
    if a.limite:
        pares, etiquetas = pares[: a.limite], etiquetas[: a.limite]
    motor = VerificadorOpenCV()

    def jpeg(img: np.ndarray) -> bytes:
        x = img if img.max() > 1.5 else img * 255
        bgr = cv2.cvtColor(np.clip(x, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        return cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes()

    filas = []
    t0 = time.perf_counter()
    for i, (par, misma) in enumerate(zip(pares, etiquetas, strict=True)):
        try:
            e1 = motor.embedding(jpeg(par[0]))
            e2 = motor.embedding(jpeg(par[1]))
            sim = cosine_similarity(e1, e2)
            decision = "coincide" if sim >= umbral else "no_coincide"
        except FaceInconclusive as exc:
            sim, decision = None, "no_concluyente"
            motivo = str(exc)
        else:
            motivo = ""
        filas.append({"par": i, "misma_persona": bool(misma), "similitud": sim, "decision": decision, "motivo": motivo})
    segundos = time.perf_counter() - t0

    def cuenta(misma: bool, decision: str) -> int:
        return sum(1 for f in filas if f["misma_persona"] == misma and f["decision"] == decision)

    vp, fn, nc_pos = cuenta(True, "coincide"), cuenta(True, "no_coincide"), cuenta(True, "no_concluyente")
    fp, vn, nc_neg = cuenta(False, "coincide"), cuenta(False, "no_coincide"), cuenta(False, "no_concluyente")
    decididos = vp + fn + fp + vn
    # «Positivo» = alerta de suplantación = el sistema dice que NO es la misma persona.
    # Se informan las dos lecturas para que no haya ambigüedad.
    m = {
        "datos": "LFW vista 2 (10 folds), 6 000 pares; scikit-learn fetch_lfw_pairs(color=True, resize=1.0, slice_=None)",
        "motor": motor.version,
        "umbral_coseno": umbral,
        "pares": len(filas),
        "misma_persona": {"coincide": vp, "no_coincide": fn, "no_concluyente": nc_pos},
        "distinta_persona": {"coincide": fp, "no_coincide": vn, "no_concluyente": nc_neg},
        "accuracy_decididos": round((vp + vn) / decididos, 4) if decididos else None,
        "accuracy_con_no_concluyentes_como_error": round((vp + vn) / len(filas), 4) if filas else None,
        # Suplantación: una persona distinta que el sistema acepta como el estudiante.
        "tasa_falsa_aceptacion": round(fp / (fp + vn), 4) if fp + vn else None,
        # Falso positivo de alerta: el estudiante verdadero marcado como «no coincide».
        "fpr_alerta_no_coincide": round(fn / (vp + fn), 4) if vp + fn else None,
        "no_concluyentes": nc_pos + nc_neg,
        "segundos": round(segundos, 1),
        "ms_por_par": round(1000 * segundos / max(1, len(filas)), 1),
    }
    (a.salida / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    (a.salida / "pares.json").write_text(json.dumps(filas, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
