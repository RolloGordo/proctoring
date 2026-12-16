# EFFICACY-AI-VOICE · Consulta a IA por voz: configuración de producción y condición de similitud con su modelo

**Tipo:** Eficacia de detección · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-16T07:48:10Z · **Commit:** `96180b0` (`fix/EN-041-observaciones-finales`)

**Qué cubre:** La configuración de los workers de producción y su modelo de similitud con el enunciado.






## Cómo se reproduce

```bash
python tests/evidencia.py EFFICACY-AI-VOICE --corridas 1
```

Comando ejecutado en `tests/eficacia/`:

```bash
python voz.py --salida corridas/EFFICACY-AI-VOICE/corrida-01
```

Requiere: acceso SSH al VPS (lee la configuración de los workers y usa su imagen).

## Código de la prueba

- `tests/eficacia/voz.py`
- `services/ai/audio_runtime.py`
- `services/api/src/proctoring_api/domain/audio_analysis.py`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`pares.json`](pares.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/eficacia/corridas/EFFICACY-AI-VOICE/corrida-01/`. Duración total de la corrida: 17.0 s; código de salida 0._
