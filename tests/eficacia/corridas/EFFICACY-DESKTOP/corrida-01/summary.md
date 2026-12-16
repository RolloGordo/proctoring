# EFFICACY-DESKTOP · Pérdida de foco y procesos sospechosos: la app de escritorio real con situaciones provocadas

**Tipo:** Eficacia de detección · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-16T08:02:41Z · **Commit:** `96180b0` (`fix/EN-041-observaciones-finales`)

**Qué cubre:** El proceso principal de la app de escritorio: su detector de foco y su monitor de procesos.




## Cómo se reproduce

```bash
python tests/evidencia.py EFFICACY-DESKTOP --corridas 1
```

Comando ejecutado en `tests/eficacia/`:

```bash
python escritorio.py --salida corridas/EFFICACY-DESKTOP/corrida-01
```

Requiere: Windows y la app compilada (npm run build en apps/desktop).

## Código de la prueba

- `tests/eficacia/escritorio.py`
- `tests/eficacia/escritorio/arnes.cjs`
- `apps/desktop/src/main/index.ts`
- `apps/desktop/src/main/processes.ts`

## Métricas

Ver `metrics.json` (cifras) y `report.md` (lectura de esas cifras).

## Archivos de esta evidencia

- [`app.log`](app.log)
- [`ensayos.json`](ensayos.json)
- [`metrics.json`](metrics.json)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/eficacia/corridas/EFFICACY-DESKTOP/corrida-01/`. Duración total de la corrida: 602.5 s; código de salida 0._
