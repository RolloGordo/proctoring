# K6-EDGE · El borde de producción con 250 visitantes, 60 peticiones/s a la API y las defensas (k6)

**Tipo:** Carga sobre producción (solo lectura) · **Resultado:** medición completa (metas en report.md) · **Fecha:** 2026-12-14T21:19:54Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** Solo lectura de producción: la página con sus recursos, `/health`, CORS y las defensas (413, 404, 401, cabeceras). No crea datos ni entra al examen.















## Cómo se reproduce

```bash
python tests/evidencia.py K6-EDGE --corridas 1
```

Comando ejecutado en `tests/carga/k6/`:

```bash
bash borde_remoto.sh ../corridas/K6-EDGE/corrida-02
```

Requiere: acceso SSH al VPS (k6 corre allí en Docker).

## Código de la prueba

- `tests/carga/k6/borde.js`
- `tests/carga/k6/borde_remoto.sh`

## Archivos de esta evidencia

- [`k6-borde.json`](k6-borde.json)
- [`k6-consola.txt`](k6-consola.txt)
- [`output.txt`](output.txt)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/carga/corridas/K6-EDGE/corrida-02/`. Duración total de la corrida: 249.9 s; código de salida 0._
