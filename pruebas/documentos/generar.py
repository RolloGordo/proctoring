"""Genera el Word y el Excel de un tipo de prueba a partir de su JSON de escenarios.

    python pruebas/documentos/generar.py <carpeta con escenarios.json y capturas> <carpeta de salida>

Formato del Word: el del ejemplo del docente (Anexo «Documento de Pruebas»): por
escenario, datos de entrada, entorno, parámetros, respuesta de otros módulos,
condiciones iniciales, resultados entregados, estado final con capturas,
requisitos de configuración (método, módulos, hardware y software),
procedimiento, dependencias; al final, listado técnico y métricas. Arial 11,
interlineado 1,5, márgenes del informe Capstone, figuras y tablas en APA 7.

Excel: la plantilla del docente («Matriz de Pruebas» + una hoja por caso), con
cada condición como fila de la matriz y cada escenario como hoja de caso.
"""

from __future__ import annotations

import json
import shutil
import sys
from copy import copy
from datetime import date
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

PLANTILLA_XLSX = Path(r"C:\Users\Usuario\Downloads\casos de prueba.xlsx")
PROYECTO = "Sistema Proctoring: supervisión de exámenes remotos con detección de consulta a IA por voz"
EQUIPO = "Silva Vega, Héctor · Rodriguez Ruiz, Rider · Zevallos Bocanegra, Pierreluiggi · Limay Capristan, Jesús"


class Doc:
    def __init__(self) -> None:
        self.d = Document()
        s = self.d.sections[0]
        s.page_height, s.page_width = Cm(29.7), Cm(21.0)
        s.top_margin = s.bottom_margin = s.right_margin = Cm(2.5)
        s.left_margin = Cm(3.0)
        st = self.d.styles["Normal"]
        st.font.name = "Arial"
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        st.font.size = Pt(11)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.space_after = Pt(4)
        for n, tam in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
            h = self.d.styles[n]
            h.font.name, h.font.size, h.font.bold = "Arial", Pt(tam), True
            h.font.color.rgb = RGBColor(0, 0, 0)
            h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        self.fig = 0
        self.tab = 0
        self._numerar_paginas()

    def _numerar_paginas(self) -> None:
        p = self.d.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run()
        for tipo, texto in (("begin", None), (None, "PAGE"), ("end", None)):
            if tipo:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), tipo)
            else:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = texto
            r._r.append(el)

    def h(self, texto: str, nivel: int = 1) -> None:
        self.d.add_heading(texto, level=nivel)

    def etiqueta(self, rotulo: str, texto: str | None = None) -> None:
        p = self.d.add_paragraph()
        p.add_run(rotulo).bold = True
        if texto:
            q = self.d.add_paragraph(texto)
            q.paragraph_format.left_indent = Cm(1.0)
            q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def p(self, texto: str, sangria: float = 1.0) -> None:
        q = self.d.add_paragraph(texto)
        q.paragraph_format.left_indent = Cm(sangria)
        q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def vinetas(self, items: list[str], numerada: bool = False) -> None:
        for i, t in enumerate(items, 1):
            q = self.d.add_paragraph((f"{i}. " if numerada else "● ") + t)
            q.paragraph_format.left_indent = Cm(1.5)
            q.paragraph_format.first_line_indent = Cm(-0.5)

    def figura(self, ruta: Path, titulo: str, fuente: str = "Elaboración propia", ancho_cm: float = 15.5) -> None:
        self.fig += 1
        a = self.d.add_paragraph()
        a.add_run(f"Figura {self.fig}").bold = True
        a.paragraph_format.keep_with_next = True
        b = self.d.add_paragraph()
        b.add_run(titulo).italic = True
        b.paragraph_format.keep_with_next = True
        c = self.d.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.keep_with_next = True
        c.add_run().add_picture(str(ruta), width=Cm(ancho_cm))
        n = self.d.add_paragraph()
        n.add_run("Nota. ").italic = True
        n.add_run(f"Fuente: {fuente}.")

    def tabla(self, titulo: str, cab: list[str], filas: list[list[Any]], anchos: list[float] | None = None) -> None:
        self.tab += 1
        a = self.d.add_paragraph()
        a.add_run(f"Tabla {self.tab}").bold = True
        a.paragraph_format.keep_with_next = True
        b = self.d.add_paragraph()
        b.add_run(titulo).italic = True
        b.paragraph_format.keep_with_next = True
        t = self.d.add_table(rows=1, cols=len(cab))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, c in enumerate(cab):
            celda = t.rows[0].cells[i]
            celda.text = ""
            r = celda.paragraphs[0].add_run(str(c))
            r.bold = True
            r.font.size = Pt(9.5)
            sombra = OxmlElement("w:shd")
            sombra.set(qn("w:fill"), "D9E2F3")
            celda._tc.get_or_add_tcPr().append(sombra)
        for f in filas:
            cells = t.add_row().cells
            for i, v in enumerate(f):
                cells[i].text = ""
                par = cells[i].paragraphs[0]
                par.paragraph_format.line_spacing = 1.0
                r = par.add_run(str(v))
                r.font.size = Pt(9.5)
                if str(v) in ("PASE", "Cumple"):
                    r.font.color.rgb = RGBColor(0x1E, 0x7B, 0x34)
                    r.bold = True
                elif str(v) in ("OBSERVADO", "No cumple"):
                    r.font.color.rgb = RGBColor(0xB0, 0x24, 0x1F)
                    r.bold = True
        if anchos:
            for fila in t.rows:
                for i, w in enumerate(anchos):
                    fila.cells[i].width = Cm(w)
        n = self.d.add_paragraph()
        n.add_run("Nota. ").italic = True
        n.add_run("Fuente: elaboración propia a partir de la ejecución registrada.")

    def salto(self) -> None:
        self.d.add_page_break()

    def guardar(self, ruta: Path) -> None:
        self.d.save(str(ruta))


def word(info: dict[str, Any], base: Path, destino: Path) -> None:
    d = Doc()
    d.h(f"Documento de Pruebas de {info['tipo']}", 1)
    d.etiqueta("Proyecto:", PROYECTO)
    d.etiqueta("Equipo:", EQUIPO)
    d.etiqueta("Fecha de ejecución:", info["fecha"])
    d.etiqueta("Descripción del Caso de Prueba:")
    d.etiqueta("Tipo de prueba a realizar:", f"Pruebas de {info['tipo']}")
    d.etiqueta("Descripción:", info["descripcion"])
    if info.get("que_se_prueba"):
        d.vinetas(info["que_se_prueba"])
    d.etiqueta("Entorno general de ejecución:", info["entorno_general"])

    for e in info["escenarios"]:
        d.h(f"Escenario {e['n']}: {e['nombre']}", 2)
        d.etiqueta("Datos de Entrada:", e["datos_entrada"])
        d.etiqueta("Entorno:", e["entorno"])
        d.etiqueta("Parámetros:")
        d.vinetas(e["parametros"])
        d.etiqueta("Respuesta de otros módulos:", e["otros_modulos"])
        d.etiqueta("Condiciones iniciales:")
        d.vinetas([c["condicion"] for c in e["condiciones"]], numerada=True)
        d.etiqueta("Datos de Salida:")
        d.etiqueta("Resultados entregados:", e.get("resumen_resultados", ""))
        d.tabla(
            f"Resultados del escenario {e['n']}: {e['nombre']}",
            ["#", "Condición", "Resultado esperado", "Resultado obtenido", "Estado"],
            [[i, c["condicion"], c["esperado"], c["obtenido"], c["estado"]] for i, c in enumerate(e["condiciones"], 1)],
            [0.8, 4.6, 4.0, 4.0, 2.0],
        )
        d.etiqueta("Estado final de las variables:", e.get("estado_final", ""))
        d.p("Se adjuntan las capturas de la prueba:")
        for c in e["capturas"]:
            d.figura(base / c["ruta"], c["titulo"], c.get("fuente", "Sistema Proctoring, entorno de pruebas"))
        d.etiqueta("Requisitos de configuración para hacer la prueba:")
        d.etiqueta("Método de Prueba:", e["metodo"])
        d.etiqueta("Módulos:", e["modulos"])
        d.etiqueta("Hardware y Software:", e.get("hw_sw", info["hw_sw"]))
        d.etiqueta("Código de la prueba:", e.get("codigo_texto", "El caso está automatizado; se muestra el fragmento real del archivo de prueba."))
        if e.get("codigo"):
            d.figura(base / e["codigo"]["captura"], f"Código de prueba del escenario {e['n']} ({e['codigo']['archivo']})")
        d.etiqueta("Procedimientos o herramientas necesarios:", e["procedimiento"])
        d.etiqueta("Dependencias o relación con otros casos de prueba:")
        d.vinetas(e["dependencias"])

    lt = info["listado_tecnico"]
    d.h("Listado técnico", 2)
    d.etiqueta("Archivos Involucrados:", lt["archivos"])
    d.etiqueta("Sistemas y Bibliotecas:")
    d.vinetas(lt["bibliotecas"])
    d.etiqueta("Errores:")
    d.vinetas(lt["errores"] or ["No se encontraron errores en esta prueba."])
    d.etiqueta("Notas:")
    d.vinetas(lt["notas"])

    d.h("Métricas obtenidas", 2)
    d.tabla(
        f"Métricas de las pruebas de {info['tipo'].lower()}",
        ["Métrica", "Valor obtenido", "Meta", "Evaluación"],
        [[m["metrica"], m["valor"], m["meta"], m["evaluacion"]] for m in info["metricas"]],
        [6.0, 3.5, 3.5, 2.5],
    )
    for g in info.get("graficos", []):
        d.figura(base / g["ruta"], g["titulo"], "Elaboración propia a partir de los resultados de la ejecución")
    if info.get("discusion"):
        d.h("Discusión de resultados", 2)
        for parrafo in info["discusion"]:
            d.p(parrafo, 0)
    d.guardar(destino)


def excel(info: dict[str, Any], destino: Path) -> None:
    shutil.copy(PLANTILLA_XLSX, destino)
    wb = load_workbook(destino)
    m = wb["Matriz de Pruebas"]
    m["B1"] = f"Plan de pruebas · {info['tipo']} · Sistema Proctoring"
    m["B3"] = f"Fecha de creación del plan de pruebas: {info['fecha']}"
    m["B4"] = "Plan de prueba creado por: Silva Vega, Héctor (con asistencia de Claude Code)"
    for r in range(7, m.max_row + 1):
        for col in range(1, 7):
            m.cell(row=r, column=col).value = None
    fila = 7
    rojo, verde = PatternFill("solid", fgColor="F8D7DA"), PatternFill("solid", fgColor="D4EDDA")
    for e in info["escenarios"]:
        estado = "PASE" if all(c["estado"] == "PASE" for c in e["condiciones"]) else "OBSERVADO"
        filas = [(str(e["n"]), e["nombre"], e["area"], estado, e.get("severidad", 3), e.get("comentario_matriz", ""))]
        for i, c in enumerate(e["condiciones"], 1):
            filas.append((f"{e['n']}.{i}", c["condicion"], e["area"], c["estado"], c.get("severidad", e.get("severidad", 3)), c.get("comentario", "") if c["estado"] == "PASE" else c["obtenido"]))
        for f in filas:
            for col, v in enumerate(f, 1):
                celda = m.cell(row=fila, column=col, value=v)
                celda.alignment = Alignment(wrap_text=True, vertical="top")
                if col == 1 and "." not in str(v):
                    celda.font = Font(bold=True)
                if col == 4:
                    celda.fill = verde if v == "PASE" else rojo
                    celda.font = Font(bold=True)
            fila += 1
        fila += 1
    m.cell(row=fila + 1, column=1, value="Severidad: 1 = baja, 2 = media, 3 = alta, 4 = crítica (impacto si el caso fallara).").font = Font(italic=True)
    m.column_dimensions["B"].width = 62
    m.column_dimensions["C"].width = 24
    m.column_dimensions["F"].width = 60

    modelo = wb["Caso de Prueba 1"]
    for e in info["escenarios"]:
        h = wb.copy_worksheet(modelo)
        h.title = f"Caso {e['n']}"[:31]
        for r in range(20, h.max_row + 1):
            for col in range(1, 6):
                try:
                    h.cell(row=r, column=col).value = None
                except AttributeError:
                    pass
        h["B2"], h["B3"], h["B4"], h["B5"] = str(e["n"]), e["area"], e["nombre"], e["rol"]
        h["B6"] = "Silva Vega, Héctor (prueba automatizada; evidencia en el Word)"
        h["B7"] = e.get("login", "cuentas de prueba del entorno aislado (dominio @pruebas.test)")
        for i in range(8):
            r = 9 + i
            for col in (2, 3, 4):
                h.cell(row=r, column=col).value = None
            if i < len(e["pasos"]):
                paso = e["pasos"][i]
                h.cell(row=r, column=2, value=paso["datos"])
                h.cell(row=r, column=3, value=paso["esperado"])
                h.cell(row=r, column=4, value=paso["resultado"])
                for col in (2, 3, 4):
                    h.cell(row=r, column=col).alignment = Alignment(wrap_text=True, vertical="top")
                h.cell(row=r, column=4).fill = verde if paso["resultado"] == "PASE" else rojo
        h["B18"] = e.get("problemas", "Ninguno")
        h["B19"] = e.get("comentarios", "")
        for col, w in zip("ABCD", (18, 55, 45, 34), strict=True):
            h.column_dimensions[col].width = w
    del wb["Caso de Prueba 1"]
    if "Ejemplos" in wb.sheetnames:
        del wb["Ejemplos"]
    wb.save(destino)


if __name__ == "__main__":
    base = Path(sys.argv[1])
    salida = Path(sys.argv[2])
    salida.mkdir(parents=True, exist_ok=True)
    info = json.loads((base / "escenarios.json").read_text(encoding="utf-8"))
    nombre = info["archivo"]
    word(info, base, salida / f"{nombre}.docx")
    excel(info, salida / f"{nombre}.xlsx")
    print(salida / f"{nombre}.docx")
    print(salida / f"{nombre}.xlsx")
