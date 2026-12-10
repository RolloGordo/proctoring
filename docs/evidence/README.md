# Evidencias de las pruebas

Cada carpeta la genera `python tests/evidencia.py <ID>` a partir de una corrida real; nada se
escribe a mano. El código de cada prueba está en `tests/` (o en la suite del servicio, para las
unitarias) y cada `summary.md` dice qué comando la produjo, en qué commit y con qué resultado.

| ID | Tipo | Qué prueba | Resultado | Casos que pasan | Corrida |
|---|---|---|---|---:|---|
| [UNIT-API](UNIT-API/summary.md) | Unitarias | API principal: dominio, casos de uso y endpoints con adaptadores en memoria | pasa | 1135/1142 | 2026-12-10 · `1ca3f61` |
| [UNIT-AI](UNIT-AI/summary.md) | Unitarias | Servicio de IA: transcripción, worker de audio, verificación facial (con dobles) | pasa | 226/232 | 2026-12-10 · `1ca3f61` |
| [UNIT-WEB](UNIT-WEB/summary.md) | Unitarias | Web (docente y examen): lógica y componentes | pasa | 386/386 | 2026-12-10 · `1ca3f61` |
| [UNIT-DESKTOP](UNIT-DESKTOP/summary.md) | Unitarias | App de escritorio: kiosco, pantallas, procesos, protocolo | pasa | 59/59 | 2026-12-10 · `1ca3f61` |
| [UNIT-AUTOSCALER](UNIT-AUTOSCALER/summary.md) | Unitarias | Autoescalador del VPS | pasa | 7/7 | 2026-12-10 · `1ca3f61` |
| [WHITE-BOX](WHITE-BOX/summary.md) | Caja blanca | Caminos básicos de las reglas críticas, con cobertura de ramas | pasa | 83/83 | 2026-12-10 · `1ca3f61` |
| BLACK-BOX | Caja negra | La API desde fuera: particiones, valores límite, tablas de decisión | sin correr | | |
| FUNCTIONAL | Funcionales | Cada funcionalidad contra su requisito | sin correr | | |
| INTEGRATION | Integración | Fronteras reales: Auth, PostgreSQL/RLS, Storage, Redis, workers de IA, Realtime | sin correr | | |
| SECURITY | Seguridad | Permisos de los clientes en la base (RLS y grants), tokens y límites de peticiones | sin correr | | |
| E2E-WEB | Extremo a extremo | Docente y estudiante en navegadores reales | sin correr | | |
| SMOKE-PROD | Humo | Producción, solo lectura: dominios, salud, cabeceras | sin correr | | |
| STRESS-STEPS | Estrés | Carga escalonada 1→5→10→30→50→100→300 estudiantes con todos los servicios (cámara, audio, transcripción) | sin correr | | |
