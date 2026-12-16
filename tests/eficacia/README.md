# Eficacia de detección

¿Detecta el sistema lo que dice detectar? Aquí se mide la **accuracy**, la **tasa de falsos
positivos (FPR)** y la **sensibilidad** de cada módulo de supervisión con datos cuya respuesta
correcta se conoce, usando el **mismo código y los mismos umbrales que producción**. La meta del
objetivo SMART es accuracy ≥ 80 % y FPR < 20 % por módulo.

Ninguna de estas pruebas graba a personas: se usan conjuntos públicos de fotos y situaciones
provocadas en la app real. Por eso miden el **detector**, no el examen completo de un
estudiante en su casa; cada `report.md` dice qué limita su conclusión.

| Prueba | Módulo | Qué se usa | Datos con respuesta conocida |
|---|---|---|---|
| `identidad.py` | Verificación de identidad | Motor del worker (YuNet + SFace int8, `services/ai/vision/opencv_sface.py`) y umbral de la API (0,363) | 6 000 pares de LFW (3 000 de la misma persona, 3 000 de distintas) |
| `escritorio.py` + `escritorio/arnes.cjs` | Pérdida de foco, procesos sospechosos | Proceso principal compilado de la app de escritorio (el del instalador) | 64 ensayos de foco (otra ventana toma el foco 0,3–8 s, o se trabaja dentro sin salir) y 35 procesos (nombres reales de Zoom, AnyDesk, OBS… y nombres parecidos inocentes) |
| `mirada.py` + `mirada/regla.ts` | Mirada fuera de pantalla | Modelo `face_landmarker.task` de la web y las reglas TypeScript de `vision-core.ts` | 4 650 fotos de Pointing'04 con el giro y la inclinación de la cabeza conocidos |
| `voz.py` | Consulta a IA por voz | Configuración real de los workers y su modelo de similitud, en un contenedor con su imagen | 20 lecturas reales del enunciado (5 condiciones) y 8 audios de habla ajena, ya transcritos por faster-whisper `small` |

Los conjuntos públicos se descargan en `tests/eficacia/.datos/` (ignorado por git) y solo se
usan para evaluar: LFW y Pointing'04 son de uso académico y no se redistribuyen aquí.

## Cómo correr

```bash
python tests/evidencia.py EFFICACY-IDENTITY EFFICACY-GAZE EFFICACY-AI-VOICE EFFICACY-DESKTOP --corridas 3
```

`EFFICACY-DESKTOP` necesita Windows y la app compilada (`npm run build` en `apps/desktop`), y abre
ventanas durante unos 10 minutos. `EFFICACY-AI-VOICE` necesita la llave SSH del servidor.

## Antes de las corridas

Una prueba del arnés de escritorio, antes de registrar corridas, detectó solo 11 de 32 pérdidas de
foco. No era la app: Windows dejaba de devolverle el foco a la ventana del examen (bloqueo de
primer plano), y sin foco de partida no hay nada que perder. El arnés ahora comprueba que la
ventana tiene el foco antes de cada ensayo, reintenta, y si no lo consigue marca el ensayo como
no evaluable (pasó 1 vez en 192). Esa prueba no se guardó como corrida porque medía el arnés.

En el equipo donde se corrió estaban abiertos AnyDesk y Discord: el monitor los vio al arrancar y,
como avisa una sola vez por proceso, esos dos ensayos se marcan como no evaluables.

<!-- corridas:inicio -->

## Corridas y logs

Cada prueba guarda **todas** sus corridas con sus logs; el README de cada una resume cuáles valen y qué dicen juntas.

| Prueba | Corridas | Válidas | Última válida |
|---|---:|---:|---|
| [EFFICACY-IDENTITY](corridas/EFFICACY-IDENTITY/README.md) | 3 | 3 | medición completa (metas en report.md) |
| [EFFICACY-DESKTOP](corridas/EFFICACY-DESKTOP/README.md) | 3 | 3 | medición completa (metas en report.md) |
| [EFFICACY-GAZE](corridas/EFFICACY-GAZE/README.md) | 3 | 3 | medición completa (metas en report.md) |
| [EFFICACY-AI-VOICE](corridas/EFFICACY-AI-VOICE/README.md) | 3 | 3 | medición completa (metas en report.md) |

<!-- corridas:fin -->
