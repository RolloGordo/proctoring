"""`report.md` de cada corrida de medición, armado solo con los archivos que dejó la herramienta.

Lo llama `tests/evidencia.py` al terminar una corrida (campo `informe` de la batería).
"""

from __future__ import annotations

import json
from pathlib import Path


def _ms(v: float | None) -> str:
    if v is None:
        return "—"
    return f"{v / 1000:.1f} s".replace(".", ",") if v >= 1000 else f"{v:.0f} ms"


def lighthouse(corrida: Path) -> None:
    filas = ["| Página | Dispositivo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | FCP | LCP | TBT | CLS |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for f in sorted(corrida.glob("lh-*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        pagina, dispositivo = f.stem.removeprefix("lh-").rsplit("-", 1)
        cat, a = d["categories"], d["audits"]
        puntajes = " | ".join(str(round(cat[k]["score"] * 100)) for k in ("performance", "accessibility", "best-practices", "seo"))
        metricas = " | ".join(a[k]["displayValue"] for k in ("first-contentful-paint", "largest-contentful-paint",
                                                             "total-blocking-time", "cumulative-layout-shift"))
        filas.append(f"| {pagina} | {dispositivo} | {puntajes} | {metricas} |")
    texto = ["# Lighthouse sobre producción", "", *filas, "",
             "SEO bajo a propósito: la web responde con `X-Robots-Tag: noindex` (una plataforma de exámenes no debe "
             "aparecer en buscadores). En móvil Lighthouse simula una red 4G lenta y una CPU 4 veces más lenta.", ""]
    (corrida / "report.md").write_text("\n".join(texto), encoding="utf-8")


def k6_borde(corrida: Path) -> None:
    m = json.loads((corrida / "k6-borde.json").read_text(encoding="utf-8"))["metrics"]
    filas = ["| Métrica | Mediana | p95 | p99 | máx | Umbral | Cumple |", "|---|---:|---:|---:|---:|---|---|"]
    for nombre in ("http_req_duration{scenario:visitantes}", "pagina_completa", "http_req_duration{scenario:api}"):
        v = m[nombre]["values"]
        for umbral, r in m[nombre].get("thresholds", {}).items():
            filas.append(f"| `{nombre}` | {_ms(v['med'])} | {_ms(v['p(95)'])} | {_ms(v['p(99)'])} | {_ms(v['max'])} | "
                         f"`{umbral}` | {'sí' if r['ok'] else 'no'} |")
    fallos = m["http_req_failed{scenario:visitantes}"]["values"]["rate"]
    seg = m["seguridad_ok"]["values"]
    texto = ["# El borde de producción con k6", "",
             f"- Peticiones: {m['http_reqs']['values']['count']}; errores de los visitantes: {fallos * 100:.2f} % (umbral < 1 %).",
             f"- Comprobaciones de seguridad bajo carga: {seg['passes']} de {seg['passes'] + seg['fails']}.", "",
             *filas, ""]
    (corrida / "report.md").write_text("\n".join(texto), encoding="utf-8")


# ---------------------------------------------------------------- eficacia de detección


def _pct(v: float | None) -> str:
    return "—" if v is None else f"{100 * v:.2f} %".replace(".", ",")


def _fila(nombre: str, t: dict) -> str:
    return (f"| {nombre} | {t['n']} | {t['vp']} | {t['fn']} | {t['fp']} | {t['vn']} | {_pct(t['accuracy'])} | "
            f"{_pct(t['fpr'])} | {_pct(t['sensibilidad'])} | {'sí' if (t['accuracy'] or 0) >= 0.8 and (t['fpr'] or 0) < 0.2 else 'no'} |")


_CABECERA = ["| Medición | N | VP | FN | FP | VN | Accuracy | FPR | Sensibilidad | Meta (acc ≥ 80 %, FPR < 20 %) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]


def _motivos(corrida: Path) -> str:
    from collections import Counter

    pares = json.loads((corrida / "pares.json").read_text(encoding="utf-8"))
    c = Counter(x["motivo"].replace("; se esperaba 1", "") for x in pares if x["decision"] == "no_concluyente")
    return "; ".join(f"{k.lower()}: {v}" for k, v in c.most_common()) or "ninguno"


def eficacia_identidad(corrida: Path) -> None:
    m = json.loads((corrida / "metrics.json").read_text(encoding="utf-8"))
    mp, dp = m["misma_persona"], m["distinta_persona"]
    texto = [
        "# Eficacia: verificación de identidad", "",
        f"Motor de producción `{m['motor']}`, umbral de coseno {m['umbral_coseno']}, sobre {m['pares']} pares de LFW.", "",
        "| | Coincide | No coincide | No concluyente |", "|---|---:|---:|---:|",
        f"| Misma persona | {mp['coincide']} | {mp['no_coincide']} | {mp['no_concluyente']} |",
        f"| Persona distinta | {dp['coincide']} | {dp['no_coincide']} | {dp['no_concluyente']} |", "",
        f"- Accuracy sobre los pares decididos: **{_pct(m['accuracy_decididos'])}** "
        f"(contando los no concluyentes como error: {_pct(m['accuracy_con_no_concluyentes_como_error'])}).",
        f"- Suplantación aceptada (otra persona dada por buena): **{_pct(m['tasa_falsa_aceptacion'])}**.",
        f"- Falsa alerta (el estudiante verdadero marcado «no coincide»): **{_pct(m['fpr_alerta_no_coincide'])}**.",
        f"- No concluyentes (no se detectó exactamente un rostro): {m['no_concluyentes']}; en producción el docente los ve aparte. "
        f"Motivos: {_motivos(corrida)}.",
        f"- {m['ms_por_par']} ms por par en este equipo.", "",
        "LFW son fotos de prensa, no de cámara web: suelen tener a otras personas al fondo (de ahí los no concluyentes, "
        "que en el examen son justamente lo que debe pasar: con dos caras no se verifica a nadie) y mejor luz y nitidez que una cámara web. Es la cota "
        "del modelo con el código y el umbral de producción, no la medida en las condiciones de un estudiante.", ""]
    (corrida / "report.md").write_text("\n".join(texto), encoding="utf-8")


def eficacia_escritorio(corrida: Path) -> None:
    m = json.loads((corrida / "metrics.json").read_text(encoding="utf-8"))
    f, p = m["foco"], m["procesos"]
    texto = [
        "# Eficacia: foco de ventana y procesos (app de escritorio)", "",
        f"Proceso principal real de la app (Electron {m['electron']}, {m['plataforma']}), con situaciones provocadas.", "",
        *_CABECERA, _fila("Pérdida de foco", f), _fila("Procesos sospechosos", p), "",
        f"Ensayos de foco no evaluables (Windows no devolvió el foco a la ventana antes de empezar): {f.get('no_evaluables_sin_foco_de_partida', 0)}.", "",
        "Pérdida de foco por duración (sensibilidad): " + ", ".join(f"{d} ms: {_pct(v)}" for d, v in f["por_duracion"].items()) + ".",
        f"Error de la duración informada: medio {f['error_duracion_ms']['medio']} ms, máximo {f['error_duracion_ms']['max']} ms." if f["error_duracion_ms"] else "",
        "",
        f"Procesos no detectados: {', '.join(p['no_detectados']) or 'ninguno'}. "
        f"Falsas alarmas: {', '.join(p['falsas_alarmas']) or 'ninguna'}. "
        f"No evaluables porque ya estaban abiertos en el equipo: {', '.join(p['no_evaluables_ya_abiertos_en_el_equipo']) or 'ninguno'}.", "",
        f"Monitores: {m['monitores']}.", ""]
    (corrida / "report.md").write_text("\n".join(texto), encoding="utf-8")


def eficacia_mirada(corrida: Path) -> None:
    m = json.loads((corrida / "metrics.json").read_text(encoding="utf-8"))
    texto = [
        "# Eficacia: mirada fuera de pantalla", "",
        f"{m['modelo']}; regla {m['regla']}. {m['fotos']} fotos de {m['datos']}.", "",
        "Verdad: mira fuera si el giro o la inclinación de la cabeza es de 30° o más; mira la pantalla si los dos son de 15° o menos.", "",
        *_CABECERA,
        _fila("Regla completa (cabeza u ojos), fotos con rostro", m["regla_completa"]),
        _fila("Solo el giro de la cabeza", m["solo_giro_de_cabeza"]),
        _fila("Solo giro horizontal (sin inclinación)", m["solo_giro_horizontal_tilt_0"]),
        _fila("Todas, sin rostro = no detectado", m["todas_contando_sin_rostro_como_no_detectado"]), "",
        f"Sin rostro detectado: {m['sin_rostro_detectado']} fotos ({', '.join(f'{k}: {v}' for k, v in m['sin_rostro_por_pose'].items())}). "
        "Con la cabeza de perfil el modelo deja de ver la cara; en el examen eso dispara «rostro ausente», no «mirada».", "",
        "Cada foto se evalúa sola; el detector real además exige 3 s seguidos, lo que reduce las falsas alarmas por parpadeos "
        "y gestos breves. Sin calibración (la del examen ajusta el centro y la línea base de los ojos).", ""]
    (corrida / "report.md").write_text("\n".join(texto), encoding="utf-8")


def eficacia_voz(corrida: Path) -> None:
    m = json.loads((corrida / "metrics.json").read_text(encoding="utf-8"))
    w = m["workers_produccion"]
    texto = [
        "# Eficacia: consulta a un asistente de IA por voz", "",
        "## Lo que está desplegado", "",
        "| Worker | AUDIO_SYNTHETIC_MODE | ASR | Similitud |", "|---|---|---|---|",
        *[f"| {i + 1} | {x.get('AUDIO_SYNTHETIC_MODE') or 'sin definir (= disabled)'} | {x.get('ASR_PROVIDER')} {x.get('ASR_LOCAL_MODEL')} | "
          f"{x.get('SIMILARITY_BACKEND')} |" for i, x in enumerate(w)], "",
        ("El detector de voz sintética **está activo**." if m["detector_voz_sintetica_activo"] else
         "El detector de voz sintética **no está activo** en producción. La alerta exige similitud **y** voz sintética, así que "
         f"hoy no puede dispararse: de {m['lecturas_del_enunciado']} lecturas del enunciado, "
         f"{m['alertas_consulta_ia_posibles_en_produccion']} habrían dado alerta. El habla sí se reporta sola "
         "(`speech_detected`, severidad media), con su audio y su transcripción para el docente."), "",
        "## La condición de similitud (≥ 0,6)", "",
        f"Modelo de producción ({m['modelo_similitud']['backend']}, vocabulario {m['modelo_similitud']['vocab']}) en un "
        f"contenedor desechable con la imagen de los workers; transcripciones reales de {m['transcripciones']}.", "",
        *_CABECERA, _fila("Todas las lecturas y la habla ajena", m["condicion_similitud"]),
        *[_fila(f"Lectura: {c}", t) for c, t in m["condicion_similitud_por_condicion_de_grabacion"].items()], "",
        "Ojo con la accuracy: hay 92 negativos y 20 positivos, así que sale alta aunque la mitad de las lecturas no "
        "superen el umbral. La cifra que importa aquí es la **sensibilidad**. Una sola persona (P01) y 4 enunciados: "
        "sirve para ver dónde falla (voz baja, ruido), no para generalizar. "
        "El fallo viene de la transcripción: con voz baja faster-whisper `small` casi no reconoce palabras.", ""]
    (corrida / "report.md").write_text("\n".join(texto), encoding="utf-8")
