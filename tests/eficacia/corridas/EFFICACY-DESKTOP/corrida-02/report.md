# Eficacia: foco de ventana y procesos (app de escritorio)

Proceso principal real de la app (Electron 44.10.2, win32 10.0.26300), con situaciones provocadas.

| Medición | N | VP | FN | FP | VN | Accuracy | FPR | Sensibilidad | Meta (acc ≥ 80 %, FPR < 20 %) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Pérdida de foco | 64 | 32 | 0 | 0 | 32 | 100,00 % | 0,00 % | 100,00 % | sí |
| Procesos sospechosos | 33 | 13 | 5 | 0 | 15 | 84,85 % | 0,00 % | 72,22 % | sí |

Ensayos de foco no evaluables (Windows no devolvió el foco a la ventana antes de empezar): 0.

Pérdida de foco por duración (sensibilidad): 300 ms: 100,00 %, 1000 ms: 100,00 %, 3000 ms: 100,00 %, 8000 ms: 100,00 %.
Error de la duración informada: medio 53.9 ms, máximo 1245 ms.

Procesos no detectados: CiscoCollabHost.exe, TeamViewer_Service.exe, VBoxSVC.exe, WhatsApp.Root.exe, RustDesk.exe. Falsas alarmas: ninguna. No evaluables porque ya estaban abiertos en el equipo: AnyDesk.exe, Discord.exe.

Monitores: no medido: no se puede conectar un monitor de verdad desde una prueba automática.
