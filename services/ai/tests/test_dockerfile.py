"""La imagen trae los modelos que el worker carga sin red."""

from pathlib import Path

import audio_runtime

DOCKERFILE = (Path(__file__).resolve().parents[1] / "Dockerfile").read_text(encoding="utf-8")


def _etapa(nombre: str) -> str:
    inicio = DOCKERFILE.index(f"AS {nombre}")
    fin = DOCKERFILE.find("\nFROM ", inicio)
    return DOCKERFILE[inicio : fin if fin != -1 else None]


def test_full_profile_bakes_the_similarity_model_at_the_pinned_revision():
    etapa = _etapa("builder-completo")
    assert "paraphrase-multilingual-MiniLM-L12-v2" in etapa
    assert f"revision='{audio_runtime.SIM_REVISION}'" in etapa


def test_full_profile_bakes_the_face_model():
    assert "FaceAnalysis(name='buffalo_sc', root='/app/models'" in _etapa("builder-completo")
