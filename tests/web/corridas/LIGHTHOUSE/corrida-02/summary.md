# LIGHTHOUSE · Lighthouse sobre las páginas públicas de producción, escritorio y móvil

**Tipo:** Rendimiento de la web · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-14T21:13:17Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** La web de producción tal como la ve un visitante: portada, ingreso, registro y privacidad. Solo lectura; no entra al examen.














## Cómo se reproduce

```bash
python tests/evidencia.py LIGHTHOUSE --corridas 1
```

Comando ejecutado en `tests/web/`:

```bash
bash lighthouse.sh corridas/LIGHTHOUSE/corrida-02
```

Requiere: acceso a internet (producción, solo lectura) y Chrome.

## Código de la prueba

- `tests/web/lighthouse.sh`

## Archivos de esta evidencia

- [`lh-login-desktop.json`](lh-login-desktop.json)
- [`lh-login-mobile.json`](lh-login-mobile.json)
- [`lh-portada-desktop.json`](lh-portada-desktop.json)
- [`lh-portada-mobile.json`](lh-portada-mobile.json)
- [`lh-privacidad-desktop.json`](lh-privacidad-desktop.json)
- [`lh-privacidad-mobile.json`](lh-privacidad-mobile.json)
- [`lh-registro-desktop.json`](lh-registro-desktop.json)
- [`lh-registro-mobile.json`](lh-registro-mobile.json)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/web/corridas/LIGHTHOUSE/corrida-02/`. Duración total de la corrida: 155.9 s; código de salida 0._
