# EFFICACY-IDENTITY · Verificación de identidad: motor y umbral de producción sobre los 6.000 pares de LFW

**Tipo:** Eficacia de detección · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-16T07:52:36Z · **Commit:** `96180b0` (`fix/EN-041-observaciones-finales`)

**Qué cubre:** El motor facial del worker (YuNet + SFace int8) con el umbral de la API, sobre fotos públicas.





## Cómo se reproduce

```bash
python tests/evidencia.py EFFICACY-IDENTITY --corridas 1
```

Comando ejecutado en `tests/eficacia/`:

```bash
uv run -q --no-project --python 3.12 --with scikit-learn --with opencv-python-headless --with numpy --with httpx --with pillow python identidad.py --salida corridas/EFFICACY-IDENTITY/corrida-01
```

Requiere: internet la primera vez (descarga LFW, ~230 MB).

## Código de la prueba

- `tests/eficacia/identidad.py`
- `services/ai/vision/opencv_sface.py`
- `services/api/src/proctoring_api/domain/identity.py`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`pares.json`](pares.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/eficacia/corridas/EFFICACY-IDENTITY/corrida-01/`. Duración total de la corrida: 283.2 s; código de salida 0._
