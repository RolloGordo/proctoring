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
