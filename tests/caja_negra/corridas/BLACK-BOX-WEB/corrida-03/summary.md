# BLACK-BOX-WEB · La interfaz con Playwright: particiones y valores límite de cada formulario, con captura de cada mensaje

**Tipo:** Caja negra · **Resultado:** PASA · **Fecha:** 2026-12-14T21:03:11Z · **Commit:** `3a59a3a` (`test/EN-040-corridas-y-logs`)

**Qué cubre:** La web real en Chromium (formularios de registro, examen, ajustes y curso) contra una API en memoria; sin base de datos, cámara ni audio.


















## Cómo se reproduce

```bash
python tests/evidencia.py BLACK-BOX-WEB --corridas 1
```

Comando ejecutado en `tests/`:

```bash
uv run -q --project carga --with pytest --with playwright python -m pytest caja_negra/test_caja_negra_web.py -v -p no:cacheprovider -o addopts= --junitxml=caja_negra/corridas/BLACK-BOX-WEB/corrida-03/junit.xml
```

Requiere: Node y uv en el equipo (levanta una API en memoria y la web en modo prueba; no toca producción).

## Código de la prueba

- `tests/caja_negra/test_caja_negra_web.py`

## Resultados

| Casos | Pasan | Fallan | Errores | Omitidas | Duración de los casos |
|---:|---:|---:|---:|---:|---:|
| 25 | 25 | 0 | 0 | 0 | 51.77 s |

## Casos con su identificador

| ID | Prueba | Técnica | Resultado | Descripción |
|---|---|---|---|---|
| CNW-01 | `test_registro_rechaza[CNW-01-datos0-nombre-Escribe tu nombre completo]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-02 | `test_registro_rechaza[CNW-02-datos1-nombre-solo puede tener letras]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-03 | `test_registro_rechaza[CNW-03-datos2-nombre-al menos un apellido]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-04 | `test_registro_rechaza[CNW-04-datos3-correo-revisa que tenga @]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-05 | `test_registro_rechaza[CNW-05-datos4-correo-revisa que tenga @]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-06 | `test_registro_rechaza[CNW-06-datos5-clave-al menos 8 caracteres]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-07 | `test_registro_rechaza[CNW-07-datos6-clave-al menos 8 caracteres]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-08 | `test_registro_rechaza[CNW-08-datos7-clave-una letra y un n\xfamero]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-09 | `test_registro_rechaza[CNW-09-datos8-confirmacion-no coinciden]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-10 | `test_registro_rechaza[CNW-10-datos9-codigo-de 6 a 12 d\xedgitos]` | PE y VL | passed | El formulario de registro rechaza cada entrada inválida con su mensaje junto al campo. |
| CNW-11 | `test_cnw11_codigo_no_admite_letras` | PE | passed | En el código de estudiante las letras no llegan a escribirse: «12ab3456» queda «123456». |
| CNW-12 | `test_cnw12_datos_validos_crean_la_cuenta` | VL | passed | Con exactamente 8 caracteres de contraseña (el mínimo) la cuenta se crea: la API responde 201. |
| CNW-13 | `test_cnw13_correo_repetido` | PE | passed | Un correo ya registrado se rechaza con su mensaje junto al campo (409 de la API). |
| CNW-14 | `test_examen_rechaza[CNW-14-datos0-al menos 3 letras o n\xfameros]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-15 | `test_examen_rechaza[CNW-15-datos1-Escribe el t\xedtulo]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-16 | `test_examen_rechaza[CNW-16-datos2-ya pasaron]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-17 | `test_examen_rechaza[CNW-17-datos3-mayor que cero]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-18 | `test_examen_rechaza[CNW-18-datos4-mayor que cero]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-19 | `test_examen_rechaza[CNW-19-datos5-no puede pasar de 300]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-20 | `test_examen_rechaza[CNW-20-datos6-no puede pasar de 60]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-21 | `test_examen_rechaza[CNW-21-datos7-desde 0]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-22 | `test_examen_rechaza[CNW-22-datos8-no puede ser mayor que la duraci\xf3n]` | PE y VL | passed | El formulario de examen rechaza cada dato fuera de rango y el examen no se crea. |
| CNW-23 | `test_cnw23_examen_valido_en_los_limites` | VL | passed | Duración 300 (máximo) y tolerancia 60 (máximo) se aceptan: el examen se crea (201) y abre su editor. |
| CNW-24 | `test_cnw24_mas_preguntas_de_las_que_hay` | VL | passed | Pedir 50 preguntas por estudiante cuando el examen tiene 7 muestra el aviso y no se guarda. |
| CNW-25 | `test_cnw25_matricular_correo_inexistente` | PE | passed | Matricular en un curso un correo sin cuenta muestra el mensaje y no agrega a nadie. |

## Archivos de esta evidencia

- [`junit.xml`](junit.xml)
- [`output.txt`](output.txt)
- [`pantallas`](pantallas)
- [`results.json`](results.json)
- [`run.json`](run.json)

_Generado por `tests/evidencia.py` en `tests/caja_negra/corridas/BLACK-BOX-WEB/corrida-03/`. Duración total de la corrida: 54.2 s; código de salida 0._
