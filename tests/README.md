# Baterías de pruebas

## Evidencias en `docs/evidence/<ID>/` (10/12/2026)

Todas las baterías se corren con un solo script, que deja su evidencia en una carpeta con nombres
fijos para que el informe pueda citarla:

```bash
python tests/evidencia.py --list         # baterías, tipo y qué necesita cada una
python tests/evidencia.py --locales      # las que corren en cualquier equipo (unitarias y caja blanca)
python tests/evidencia.py SECURITY STRESS-STEPS AVAILABILITY   # con el entorno aislado arriba
```

Cada `docs/evidence/<ID>/` tiene `output.txt` (salida de la herramienta), `junit.xml`, `results.json`
(casos con su ID y técnica), `run.json` (comando, commit, fecha, duración, código de salida) y
`summary.md`, armado solo con esos archivos. Las de carga añaden el HTML y los CSV de Locust, los CSV de
recursos, `metrics.json` y `report.md`. `docs/evidence/README.md` es el índice.

| Carpeta | Tipo nuevo | Qué mide |
|---|---|---|
| `seguridad/` | Seguridad | Grants y RLS vistos desde PostgREST, tokens falsos, límites, registro, inyección |
| `carga/escalones.py` | Estrés escalonado | 1→300 estudiantes con todo encendido (HTTP, rostro, capturas, voz): capacidad del VPS y umbral para escalar |
| `carga/disponibilidad.py` | Disponibilidad | MTTR con caídas provocadas y MTBF de producción (cota inferior) |
| `web/lighthouse.sh` | Rendimiento de la web | Lighthouse 12.6.1 sobre las páginas públicas de producción, escritorio y móvil |
| `calidad/metricas_codigo.py` | Calidad del código | Cobertura del dominio, complejidad ciclomática (radon) y mutación (mutmut) |

Las corridas que no rehace `evidencia.py` se llevan a `docs/evidence/` con su propio script, que copia los
archivos originales y arma el `summary.md` solo con ellos:

- `evidencias/importar_bateria_completa.py`: la batería del 18/11 (Locust, k6, Realtime, cola de IA,
  navegadores), Lighthouse y k6 del borde del 11/12, y las mediciones de los modelos de IA (06/11).
- `evidencias/importar_previas.py`: la carga del 02/12 y las pruebas exploratorias con agentes.

Cada carpeta dice **qué cubre** (todos los servicios como un examen real, o solo una parte); el índice
`docs/evidence/README.md` lo repite en una columna.

## Baterías del 27/11/2026

Ocho tipos de prueba, cada uno con su informe en PDF generado desde los resultados de la corrida
(`tests/informes/`). Ninguna cifra de un informe se escribe a mano.

| Carpeta | Tipo | Contra qué corre |
|---|---|---|
| (suites de cada servicio) | Unitarias | Cada componente aislado: `services/api`, `services/ai`, `apps/web`, `apps/desktop`, `deploy/autoescalado` |
| `caja_negra/` | Caja negra | La API desde fuera: particiones, valores límite, tablas de decisión, estados |
| `e2e/` | Extremo a extremo | Navegadores reales (`test_e2e_web.py`) y la app Electron real (`escritorio.mjs`) |
| `integracion/` | Integración | Las fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime |
| `humo/` | Humo | **Producción**, solo lectura: se repite tras cada despliegue |
| `funcional/` | Funcionales | Cada funcionalidad contra su requisito |
| `caja_blanca/` | Caja blanca | Caminos básicos de las reglas críticas; con cobertura de ramas, radon y mutmut |
| (agentes de IA) | Exploratorias con agentes | Tres agentes autónomos con perfiles distintos sobre el entorno aislado |

Todo lo que escribe datos corre contra el **entorno aislado** de `tests/carga/` (Supabase local, réplicas
de la API, Redis, workers de IA), nunca contra producción: crea sus propias cuentas con
`comun.persona()`. Cada prueba documenta en su docstring `ID | técnica | resultado esperado`, y
`conftest.py` lo vuelca a JSON (`RESULTADOS=…`) para el informe.

```bash
# entorno aislado arriba (tests/carga/README.md), desde tests/
RESULTADOS=caja-negra.json uv run --project carga --with pytest python -m pytest caja_negra
RESULTADOS=integracion.json uv run --project carga --with pytest --with websockets python -m pytest integracion
RESULTADOS=funcional.json uv run --project carga --with pytest python -m pytest funcional
CAPTURAS=capturas RESULTADOS=e2e-web.json uv run --project carga --with playwright --with pytest python -m pytest e2e/test_e2e_web.py

# producción, solo lectura
uv run --no-project --with pytest --with httpx --with websockets --with playwright python -m pytest humo

# caja blanca, con el entorno de la API
cd ../services/api && uv run pytest ../../tests/caja_blanca --cov=proctoring_api.domain --cov-branch
```
