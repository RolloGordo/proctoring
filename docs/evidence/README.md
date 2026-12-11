# Evidencias de las pruebas

Cada carpeta la genera `python tests/evidencia.py <ID>` a partir de una corrida real; nada se
escribe a mano. El código de cada prueba está en `tests/` (o en la suite del servicio, para las
unitarias) y cada `summary.md` dice qué comando la produjo, en qué commit y con qué resultado.

| ID | Tipo | Qué prueba | Resultado | Casos que pasan | Corrida |
|---|---|---|---|---:|---|
| [UNIT-API](UNIT-API/summary.md) | Unitarias | API principal: dominio, casos de uso y endpoints con adaptadores en memoria | pasa | 1182/1189 | 2026-12-11 · `58e0379` |
| [UNIT-AI](UNIT-AI/summary.md) | Unitarias | Servicio de IA: transcripción, worker de audio, verificación facial (con dobles) | pasa | 229/235 | 2026-12-11 · `b5bf2db` |
| [UNIT-WEB](UNIT-WEB/summary.md) | Unitarias | Web (docente y examen): lógica y componentes | pasa | 390/390 | 2026-12-11 · `58e0379` |
| [UNIT-DESKTOP](UNIT-DESKTOP/summary.md) | Unitarias | App de escritorio: kiosco, pantallas, procesos, protocolo | pasa | 65/65 | 2026-12-11 · `58e0379` |
| [UNIT-AUTOSCALER](UNIT-AUTOSCALER/summary.md) | Unitarias | Autoescalador del VPS | pasa | 7/7 | 2026-12-10 · `bd1aedb` |
| [WHITE-BOX](WHITE-BOX/summary.md) | Caja blanca | Caminos básicos de las reglas críticas, con cobertura de ramas | pasa | 83/83 | 2026-12-10 · `bd1aedb` |
| [BLACK-BOX](BLACK-BOX/summary.md) | Caja negra | La API desde fuera: particiones, valores límite, tablas de decisión | pasa | 105/105 | 2026-12-10 · `5147e95` |
| [FUNCTIONAL](FUNCTIONAL/summary.md) | Funcionales | Cada funcionalidad contra su requisito | pasa | 28/28 | 2026-12-10 · `5147e95` |
| [INTEGRATION](INTEGRATION/summary.md) | Integración | Fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime | pasa | 18/18 | 2026-12-11 · `543fad1` |
| [SECURITY](SECURITY/summary.md) | Seguridad | Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones | pasa | 41/41 | 2026-12-10 · `5147e95` |
| [E2E-WEB](E2E-WEB/summary.md) | Extremo a extremo | Docente y estudiante en navegadores reales | pasa | 15/15 | 2026-12-10 · `5147e95` |
| [SMOKE-PROD](SMOKE-PROD/summary.md) | Humo | Producción, solo lectura: dominios, salud, cabeceras | pasa | 33/33 | 2026-12-10 · `bd1aedb` |
| [STRESS-STEPS](STRESS-STEPS/summary.md) | Estrés | Carga escalonada 1→5→10→30→50→100→300 estudiantes con todos los servicios (cámara, audio, transcripción) | medición completa (metas en report.md) | — | 2026-12-11 · `543fad1` |
| [AVAILABILITY](AVAILABILITY/summary.md) | Disponibilidad | MTTR con caídas provocadas (una réplica, todas, Redis) y MTBF observado en producción | medición completa (metas en report.md) | — | 2026-12-10 · `8d19000` |
| [EXPLORATORY-AGENTS](EXPLORATORY-AGENTS/summary.md) | Exploratorias con agentes de IA | Tres agentes autónomos (docente, tramposo, atacante) | 22 corregidos, 2 mitigados, 0 sin corregir (de 24) | — | 2026-12-02 · `2d424f5` |
| [LOAD](LOAD/summary.md) | Carga | Exámenes completos con 60, 300 y 1.020 estudiantes a la vez (Locust) | medición completa (metas en summary.md) | — | 2026-12-02 · `2d424f5` |
