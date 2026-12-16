"""Eficacia del detector de mirada fuera de pantalla con el modelo y la regla de la web.

- Modelo: el mismo `face_landmarker.task` que sirve la web (`apps/web/public/mediapipe/`), con
  blendshapes y matriz de transformación facial, corrido con MediaPipe para Python.
- Regla: el código TypeScript real de `vision-core.ts` (giro de la cabeza > 25° o los ojos
  hacia abajo o a un lado), con los ajustes por defecto, sin calibrar. Ver `mirada/regla.ts`.

Datos: Pointing'04 Head Pose Image Database (Gourier, Hall y Crowley, 2004): 15 personas
fotografiadas con el giro (pan) y la inclinación (tilt) de la cabeza conocidos, en pasos de
15°. Se usa la copia pública de Hugging Face `StevenLe456/head-pose` (primer archivo, 4 650
fotos); solo para evaluar, sin redistribuirla.

Verdad de cada foto:
- **mira fuera** si el giro o la inclinación es de 30° o más;
- **mira la pantalla** si los dos son de 15° o menos.
Como las etiquetas van de 15 en 15, no hay fotos dudosas cerca del umbral de 25°.

El detector real exige además 3 s seguidos; aquí se evalúa cada fotograma, que es lo que
decide si ese tiempo empieza a contar.

Uso: uv run python mirada.py --salida <carpeta>
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
MODELO = RAIZ / "apps/web/public/mediapipe/face_landmarker.task"
DATOS = AQUI / ".datos" / "head-pose"


def medir(salida: Path, limite: int) -> list[dict]:
    import mediapipe as mp
    import numpy as np
    import pyarrow.parquet as pq
    from huggingface_hub import hf_hub_download
    from mediapipe.tasks.python import vision
    from mediapipe.tasks.python.core.base_options import BaseOptions
    from PIL import Image

    archivo = hf_hub_download("StevenLe456/head-pose", "data/train-00000-of-00003.parquet",
                              repo_type="dataset", local_dir=str(DATOS))
    tabla = pq.read_table(archivo)
    imagenes, etiquetas = tabla.column("x").to_pylist(), tabla.column("y").to_pylist()
    if limite:
        imagenes, etiquetas = imagenes[:limite], etiquetas[:limite]
    opciones = vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(MODELO)),
        running_mode=vision.RunningMode.IMAGE, num_faces=2,
        output_face_blendshapes=True, output_facial_transformation_matrixes=True)
    filas = []
    with vision.FaceLandmarker.create_from_options(opciones) as lm:
        for img, (tilt, pan) in zip(imagenes, etiquetas, strict=True):
            rgb = np.asarray(Image.open(io.BytesIO(img["bytes"])).convert("RGB"))
            r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
            caras = len(r.face_landmarks)
            matriz = [float(v) for v in np.asarray(r.facial_transformation_matrixes[0]).flatten()] if caras else None
            bs = [{"categoryName": c.category_name, "score": float(c.score)} for c in r.face_blendshapes[0]] if caras else None
            filas.append({"tilt": tilt, "pan": pan, "caras": caras, "matriz": matriz, "blendshapes": bs})
    return filas


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--limite", type=int, default=0)
    a = p.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    filas = medir(a.salida, a.limite)
    entrada, decis = a.salida / "mediciones.json", a.salida / "decisiones.json"
    entrada.write_text(json.dumps(filas), encoding="utf-8")
    regla = a.salida / "regla.cjs"
    esbuild = RAIZ / "apps/web/node_modules/.bin/esbuild"
    subprocess.run([str(esbuild) + (".cmd" if sys.platform == "win32" else ""), str(AQUI / "mirada/regla.ts"), "--bundle",
                    "--platform=node", "--format=cjs", f"--outfile={regla}", "--log-level=warning"], check=True)
    subprocess.run(["node", str(regla), str(entrada), str(decis), "25"], check=True)
    regla.unlink()
    decisiones = json.loads(decis.read_text(encoding="utf-8"))
    ensayos = []
    for f, d in zip(filas, decisiones, strict=True):
        fuera = abs(f["pan"]) >= 30 or abs(f["tilt"]) >= 30
        ensayos.append({"tilt": f["tilt"], "pan": f["pan"], "caras": f["caras"], "mira_fuera": fuera,
                        "detectado": d["activa"], "cabeza": d["cabeza"], "ojos": d["ojos"],
                        "yaw_medido": None if d["yaw"] is None else round(d["yaw"], 1)})
    (a.salida / "ensayos.json").write_text(json.dumps(ensayos), encoding="utf-8")
    entrada.unlink()
    decis.unlink()

    def matriz(sub: list[dict], clave: str = "detectado") -> dict:
        vp = sum(1 for e in sub if e["mira_fuera"] and e[clave])
        fn = sum(1 for e in sub if e["mira_fuera"] and not e[clave])
        fp = sum(1 for e in sub if not e["mira_fuera"] and e[clave])
        vn = sum(1 for e in sub if not e["mira_fuera"] and not e[clave])
        n = vp + fn + fp + vn
        return {"n": n, "vp": vp, "fn": fn, "fp": fp, "vn": vn,
                "accuracy": round((vp + vn) / n, 4) if n else None,
                "fpr": round(fp / (fp + vn), 4) if fp + vn else None,
                "sensibilidad": round(vp / (vp + fn), 4) if vp + fn else None}

    con_rostro = [e for e in ensayos if e["caras"] >= 1]
    # Solo giro horizontal (el caso de mirar a otra pantalla o a un compañero), sin inclinación.
    horizontal = [e for e in con_rostro if e["tilt"] == 0]
    m = {
        "datos": "Pointing'04 Head Pose (copia HF StevenLe456/head-pose, archivo 1 de 3)",
        "modelo": "face_landmarker.task de la web (MediaPipe para Python)",
        "regla": "vision-core.ts: |yaw| > 25° o reglaOjos con LIMITES_OJOS_POR_DEFECTO (sin calibrar)",
        "fotos": len(ensayos),
        "sin_rostro_detectado": sum(1 for e in ensayos if e["caras"] == 0),
        "sin_rostro_por_pose": dict(sorted(Counter(f"pan {e['pan']}" for e in ensayos if e["caras"] == 0).items())),
        "regla_completa": matriz(con_rostro),
        "solo_giro_de_cabeza": matriz(con_rostro, "cabeza"),
        "solo_giro_horizontal_tilt_0": matriz(horizontal),
        "todas_contando_sin_rostro_como_no_detectado": matriz(ensayos),
        "segundos": round(time.perf_counter() - t0, 1),
    }
    (a.salida / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
