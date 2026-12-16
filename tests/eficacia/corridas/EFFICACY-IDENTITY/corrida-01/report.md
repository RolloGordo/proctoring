# Eficacia: verificación de identidad

Motor de producción `opencv/yunet-2023mar+sface-2021dec-int8-cpu`, umbral de coseno 0.363, sobre 6000 pares de LFW.

| | Coincide | No coincide | No concluyente |
|---|---:|---:|---:|
| Misma persona | 2264 | 42 | 694 |
| Persona distinta | 1 | 2337 | 662 |

- Accuracy sobre los pares decididos: **99,07 %** (contando los no concluyentes como error: 76,68 %).
- Suplantación aceptada (otra persona dada por buena): **0,04 %**.
- Falsa alerta (el estudiante verdadero marcado «no coincide»): **1,82 %**.
- No concluyentes (no se detectó exactamente un rostro): 1356; en producción el docente los ve aparte. Motivos: se detectaron 2 rostros: 1143; se detectaron 3 rostros: 180; se detectaron 4 rostros: 30; se detectaron 5 rostros: 3.
- 40.4 ms por par en este equipo.

LFW son fotos de prensa, no de cámara web: suelen tener a otras personas al fondo (de ahí los no concluyentes, que en el examen son justamente lo que debe pasar: con dos caras no se verifica a nadie) y mejor luz y nitidez que una cámara web. Es la cota del modelo con el código y el umbral de producción, no la medida en las condiciones de un estudiante.
