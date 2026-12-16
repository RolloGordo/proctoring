# EFFICACY-GAZE · Mirada fuera de pantalla: modelo y regla de la web sobre fotos con la pose de la cabeza conocida

**Tipo:** Eficacia de detección · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-16T08:03:37Z · **Commit:** `96180b0` (`fix/EN-041-observaciones-finales`)

**Qué cubre:** El modelo de rostro de la web y las reglas de vision-core.ts (giro de la cabeza y ojos).




## Cómo se reproduce

```bash
python tests/evidencia.py EFFICACY-GAZE --corridas 1
```

Comando ejecutado en `tests/eficacia/`:

```bash
uv run -q --no-project --python 3.12 --with mediapipe --with pyarrow --with huggingface_hub --with pillow --with numpy python mirada.py --salida corridas/EFFICACY-GAZE/corrida-02
```

Requiere: internet la primera vez (descarga Pointing'04, ~440 MB) y Node.

## Código de la prueba

- `tests/eficacia/mirada.py`
- `tests/eficacia/mirada/regla.ts`
- `apps/web/src/supervision/detectores/vision-core.ts`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`ensayos.json`](ensayos.json)
- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/eficacia/corridas/EFFICACY-GAZE/corrida-02/`. Duración total de la corrida: 58.7 s; código de salida 0._
