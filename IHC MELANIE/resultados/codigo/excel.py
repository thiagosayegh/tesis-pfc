"""Arma el Excel de cuantificación con las 5 imágenes elegidas por animal y copia las superposiciones."""
import os, sys, shutil, csv
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
sys.path.insert(0, os.path.dirname(__file__))
from ets import animales, px_um

AQUI = os.path.dirname(__file__)
RES = r"C:/Users/Thiago/tesis-pfc/IHC MELANIE/resultados"

ELEGIDAS = {
    "C1R1": ["20260818_002", "20260818_005", "20260818_009", "20260818_011", "20260818_013"],
    "C1R2": ["20260818_015", "20260818_017", "20260818_019", "20260818_023", "20260818_025"],
    "C2R1": ["20260818_027", "20260818_031", "20260818_033", "20260818_035", "20260818_037"],
    "C2R2": ["20260818_039", "20260818_040", "20260818_042", "20260818_048", "20260818_050"],
    "C3R1": ["20260819_003", "20260819_005", "20260819_007", "20260819_011", "20260819_013"],
    "C3R2": ["20260819_015", "20260819_017", "20260819_019", "20260819_023"],
    "C4R1": ["20260819_026", "20260819_028", "20260819_030", "20260819_032", "20260819_034"],
    "C4R2": ["20260819_036", "20260819_038", "20260819_040", "20260819_042", "20260819_046"],
    "Adultos 1": ["20260824_088", "20260824_092", "20260824_094", "20260824_096", "20260824_100"],
    "Adultos 2": ["20260824_102", "20260824_104", "20260824_106", "20260824_113", "20260824_115"],
    "Adultos 3": ["20260824_117", "20260824_119", "20260824_121", "20260824_123", "20260824_125"],
    "Adultos 4": ["20260824_130", "20260824_135", "20260824_139", "20260828_010", "20260828_014"],
    "Adultos 5": ["20260828_016", "20260828_017", "20260828_019", "20260828_020"],
    "Adultos 6": ["20260828_022", "20260828_023", "20260828_024", "20260828_026"],
    "Adultos 7": ["20260828_034", "20260828_036", "20260828_038", "20260828_044", "20260828_046"],
    "Juv 1": ["20260819_048", "20260819_052", "20260819_054", "20260819_060", "20260819_062"],
    "Juv 2": ["20260819_070", "20260819_072", "20260819_074", "20260824_007", "20260824_009"],
    "Juv 3": ["20260824_011", "20260824_019", "20260824_021", "20260824_025", "20260824_027"],
    "Juv 4": ["20260824_031", "20260824_033", "20260824_037", "20260824_042", "20260824_044"],
    "Juv 5": ["20260824_048", "20260824_054", "20260824_058", "20260824_060", "20260824_062"],
    "Juv 6": ["20260824_066", "20260824_070", "20260824_074", "20260824_076", "20260824_080"],
}
DESCARTE = {
    "20260818_007": "un solo labio y menos nítida", "20260818_021": "la ROI une dos labios e incluye un artefacto",
    "20260818_029": "tejido dañado", "20260818_044": "pliegue del tejido en el borde", "20260818_046": "pliegue del tejido en el borde",
    "20260819_009": "ROI del labio 2 irregular", "20260819_021": "resto de tejido sobre el corte; no se detectó la capa granular",
    "20260819_044": "no se detectó uno de los labios", "20260824_090": "mancha sobre el corte y color distinto",
    "20260824_098": "desgarro del tejido", "20260824_108": "desenfocada", "20260824_110": "desenfocada",
    "20260824_133": "es CA3, no el giro dentado", "20260824_137": "tejido dañado en el borde", "20260828_029": "hueco en el tejido",
    "20260828_040": "no se detectó la capa granular", "20260819_068": "ROI irregular", "20260819_076": "labio cortado",
    "20260819_078": "la ROI incluye parte del hilus", "20260824_035": "los dos labios unidos en la cresta",
    "20260824_039": "desenfocada", "20260824_040": "tejido dañado",
}
OBS = {
    "20260828_020": "El otro labio queda en el borde inferior del campo y no se midió.",
    "20260818_023": "La ROI del labio 1 incluye una zona fuera de la capa granular (abajo a la derecha).",
    "20260828_017": "Imagen algo menos nítida (Adultos 5 solo tiene 4 imágenes a 20x).",
}


def grupo(a):
    return "Control" if a.startswith("C") else ("Adulto" if a.startswith("Adultos") else "Juvenil")


def main():
    filas = [r for r in csv.DictReader(open(os.path.join(AQUI, "medidas.csv"), encoding="utf-8"))]
    por = {}
    for r in filas:
        por.setdefault(r["imagen"], []).append(r)
    shutil.rmtree(os.path.join(RES, "superposiciones"), ignore_errors=True)
    os.makedirs(os.path.join(RES, "superposiciones"), exist_ok=True)

    wb = Workbook()
    F = Font(name="Arial", size=10); FB = Font(name="Arial", size=10, bold=True); FW = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    HEAD = PatternFill("solid", fgColor="305496"); INPUT = PatternFill("solid", fgColor="FFF2CC")
    thin = Side(style="thin", color="BFBFBF")

    def encabezado(ws, cols, anchos):
        ws.append(cols)
        for i, w in enumerate(anchos, 1):
            c = ws.cell(row=1, column=i); c.font = FW; c.fill = HEAD
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.row_dimensions[1].height = 45
        ws.freeze_panes = "A2"

    # ---------- hoja 1: por labio ----------
    ws = wb.active; ws.title = "Por labio"
    fila_labio = {}
    encabezado(ws, ["Animal", "Grupo", "Imagen", "Labio (ver superposición)", "Inferior / superior (revisar)",
                    "PCNA: área ROI GCL/SGZ (µm²)", "PCNA: área ROI (mm²)", "PCNA+ muy brillantes (n)", "PCNA+ / mm²",
                    "Neuronas DCX+ (n)", "Neuronas DCX+ / mm²", "PCNA+/DCX+ (n)", "PCNA+/DCX+ / mm²",
                    "DCX: área ROI GCL+SGZ+ML (µm²)", "DCX: área positiva (%)", "DCX: media (gris)", "DCX: densidad integrada",
                    "DCX: mín. (gris)", "DCX: máx. (gris)", "Fondo: cuadrado de 40 µm al lado del labio (gris)", "DCX: MFI corregida",
                    "DCX: área positiva solo GCL/SGZ (%)", "Lado de la ML según", "Labio cortado por el borde del campo", "Observaciones",
                    "Ref.: fondo a la misma distancia del centro del campo (gris)", "Ref.: MFI con ese fondo",
                    "aux: área DCX+ (µm²)", "aux: media × área", "aux: MFI corr × área"],
               [11, 9, 14, 9, 12, 12, 10, 10, 10, 10, 10, 10, 10, 12, 10, 10, 14, 9, 9, 13, 11, 11, 11, 11, 45, 12, 12, 11, 13, 13])
    for an, ims in ELEGIDAS.items():
        for n in ims:
            for r in por[n]:
                i = ws.max_row + 1
                fila_labio[(n, r["labio"])] = i
                ws.append([an, grupo(an), n + ".vsi", "L" + r["labio"], r["labio_nombre"],
                           round(float(r["area_um2"]), 1), f"=F{i}/1000000", int(r["rfp_brillantes"]), f"=H{i}/G{i}",
                           int(r["dcx_celulas"]), f"=J{i}/G{i}", int(r["dobles"]), f"=L{i}/G{i}",
                           round(float(r["area_dcx_um2"]), 1), round(float(r["dcx_area_pct"]), 3), round(float(r["dcx_media"]), 1),
                           f"=P{i}*N{i}", int(float(r["dcx_min"])), int(float(r["dcx_max"])), round(float(r["fondo"]), 1), f"=P{i}-T{i}",
                           round(float(r["dcx_area_pct_gcl"]), 3), r["lado_hilus"], "sí" if r["toca_borde"] == "True" else "no",
                           OBS.get(n, "") if r["labio"] == "1" else "",
                           round(float(r["fondo_radio"]), 1), f"=P{i}-Z{i}",
                           f"=N{i}*O{i}/100", f"=P{i}*N{i}", f"=U{i}*N{i}"])
                ws.cell(row=i, column=5).fill = INPUT
            shutil.copy(os.path.join(AQUI, "sup", n + ".jpg"), os.path.join(RES, "superposiciones", f"{an} - {n}.jpg"))
    n1 = ws.max_row
    for row in ws.iter_rows(min_row=2, max_row=n1):
        for c in row:
            c.font = F; c.border = Border(bottom=thin)
    for i in range(2, n1 + 1):
        ws.cell(row=i, column=7).number_format = "0.0000"
        for col in (9, 11, 13): ws.cell(row=i, column=col).number_format = "0.0"
        for col in (15, 22): ws.cell(row=i, column=col).number_format = "0.00"
        for col in (6, 14, 16, 20, 21, 26, 27, 28, 29, 30): ws.cell(row=i, column=col).number_format = "#,##0.0"
        ws.cell(row=i, column=17).number_format = "#,##0"
    for col in ("AB", "AC", "AD"):
        ws.column_dimensions[col].hidden = True
    ws.auto_filter.ref = f"A1:AA{n1}"

    # ---------- hoja 2: por imagen ----------
    w2 = wb.create_sheet("Por imagen")
    encabezado(w2, ["Animal", "Grupo", "Imagen", "Labios medidos", "PCNA: área ROI total (µm²)", "PCNA+ muy brillantes (n)",
                    "PCNA+ / mm²", "Neuronas DCX+ (n)", "Neuronas DCX+ / mm²", "PCNA+/DCX+ (n)", "PCNA+/DCX+ / mm²",
                    "DCX: área ROI total (µm²)", "DCX: área positiva (%)", "DCX: media (gris)", "Fondo (gris)", "DCX: MFI corregida"],
               [11, 9, 14, 9, 13, 10, 10, 10, 10, 10, 10, 13, 10, 10, 10, 11])
    R = f"'Por labio'!$C$2:$C${n1}"
    for an, ims in ELEGIDAS.items():
        for n in ims:
            i = w2.max_row + 1
            s = lambda col: f"SUMIFS('Por labio'!${col}$2:${col}${n1},{R},C{i})"
            w2.append([an, grupo(an), n + ".vsi", f"=COUNTIFS({R},C{i})", "=" + s("F"), "=" + s("H"),
                       f"=F{i}/(E{i}/1000000)", "=" + s("J"), f"=H{i}/(E{i}/1000000)", "=" + s("L"), f"=J{i}/(E{i}/1000000)",
                       "=" + s("N"), f"={s('AB')}/L{i}*100", f"={s('AC')}/L{i}",
                       f"={s('AC')}/L{i}-{s('AD')}/L{i}", f"={s('AD')}/L{i}"])
    n2 = w2.max_row
    for row in w2.iter_rows(min_row=2, max_row=n2):
        for c in row: c.font = F; c.border = Border(bottom=thin)
    for i in range(2, n2 + 1):
        for col, fmt in ((5, "#,##0.0"), (7, "0.0"), (9, "0.0"), (11, "0.0"), (12, "#,##0.0"), (13, "0.00"), (14, "#,##0.0"), (15, "#,##0.0"), (16, "#,##0.0")):
            w2.cell(row=i, column=col).number_format = fmt

    # ---------- hoja 3: por animal ----------
    w3 = wb.create_sheet("Por animal")
    encabezado(w3, ["Animal", "Grupo", "Imágenes", "PCNA+ / mm²", "Neuronas DCX+ / mm²", "PCNA+/DCX+ / mm²",
                    "DCX: área positiva (%)", "DCX: media (gris)", "DCX: MFI corregida",
                    "PCNA+ por imagen (n)", "Neuronas DCX+ por imagen (n)", "PCNA+/DCX+ por imagen (n)"],
               [11, 9, 9, 10, 11, 11, 11, 11, 11, 11, 11, 11])
    A2 = f"'Por imagen'!$A$2:$A${n2}"
    for an in ELEGIDAS:
        i = w3.max_row + 1
        av = lambda col: f"=AVERAGEIFS('Por imagen'!${col}$2:${col}${n2},{A2},A{i})"
        w3.append([an, grupo(an), f"=COUNTIFS({A2},A{i})", av("G"), av("I"), av("K"), av("M"), av("N"), av("P"),
                   av("F"), av("H"), av("J")])
    n3 = w3.max_row
    for row in w3.iter_rows(min_row=2, max_row=n3):
        for c in row: c.font = F; c.border = Border(bottom=thin)
    for i in range(2, n3 + 1):
        for col, fmt in ((4, "0.0"), (5, "0.0"), (6, "0.0"), (7, "0.00"), (8, "#,##0.0"), (9, "#,##0.0"), (10, "0.0"), (11, "0.0"), (12, "0.0")):
            w3.cell(row=i, column=col).number_format = fmt

    # ---------- hoja 3b: por animal y labio ----------
    w3b = wb.create_sheet("Por animal y labio")
    encabezado(w3b, ["Animal", "Grupo", "Labio", "Labios medidos", "PCNA+ / mm²", "Neuronas DCX+ / mm²", "PCNA+/DCX+ / mm²",
                     "DCX: área positiva (%)"], [11, 9, 10, 9, 10, 11, 11, 11])
    LA, LE = f"'Por labio'!$A$2:$A${n1}", f"'Por labio'!$E$2:$E${n1}"
    for an in ELEGIDAS:
        for lb in ("inferior", "superior"):
            i = w3b.max_row + 1
            av = lambda col: f"=IFERROR(AVERAGEIFS('Por labio'!${col}$2:${col}${n1},{LA},A{i},{LE},C{i}),\"\")"
            w3b.append([an, grupo(an), lb, f"=COUNTIFS({LA},A{i},{LE},C{i})", av("I"), av("K"), av("M"), av("O")])
    for row in w3b.iter_rows(min_row=2):
        for c in row: c.font = F; c.border = Border(bottom=thin)
        for c in row[4:7]: c.number_format = "0.0"
        row[7].number_format = "0.00"

    # ---------- hoja 3c: comparación con la tesis ----------
    w3c = wb.create_sheet("Comparación con la tesis")
    encabezado(w3c, ["Medida", "Tesis: control juvenil", "Tesis: control adulto", "Ahora: controles (8 animales)",
                     "Ahora: adultos (7)", "Ahora: juveniles (6)", "Nota"], [34, 14, 14, 14, 14, 14, 70])
    PA, PB = f"'Por animal'!$B$2:$B${n3}", "'Por animal'!"
    g = lambda col, gr: f"=AVERAGEIFS({PB}${col}$2:${col}${n3},{PA},\"{gr}\")"
    filas_c = [
        ("PCNA+ / mm²", 2310, 1995, "D", "La tesis cuenta en un área fija alrededor de la SGZ (~0,0095 mm²: todos sus valores son múltiplos de 105); acá el área es toda la GCL/SGZ (~0,03-0,09 mm² por labio). Las densidades no son comparables directamente."),
        ("Neuronas DCX+ / mm²", 8400, 7350, "E", "Ídem."),
        ("PCNA+/DCX+ / mm²", 2205, 2310, "F", "Ídem."),
        ("PCNA+ por imagen (n)", "=B2/105", "=C2/105", "J", "Tesis: densidad / 105 (suponiendo un área de conteo de 1/105 mm² por imagen)."),
        ("Neuronas DCX+ por imagen (n)", "=B3/105", "=C3/105", "K", "Ídem."),
        ("PCNA+/DCX+ por imagen (n)", "=B4/105", "=C4/105", "L", "Ídem."),
    ]
    for med, tj, ta, col, nota in filas_c:
        w3c.append([med, tj, ta, g(col, "Control"), g(col, "Adulto"), g(col, "Juvenil"), nota])
    for row in w3c.iter_rows(min_row=2):
        for c in row:
            c.font = F; c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in row[1:6]: c.number_format = "#,##0.0"
    w3c.append([])
    w3c.append(["Tesis: media de 20 cortes (4 animales × 5 cortes) por grupo, de 'Resultados inmucitoquimica/IHC_para_Prism_Grouped.xlsx'. Ahora: media de los animales del grupo (cada animal = promedio de sus imágenes)."])
    w3c.cell(row=w3c.max_row, column=1).font = F

    # ---------- hoja 3d: DCX medido en Fiji ----------
    fj = {}
    for r in csv.DictReader(open(os.path.join(RES, "fiji", "medidas_fiji_olympus.csv"), encoding="utf-8")):
        fj[(r["imagen"], r["labio"], r["medida"])] = r
    w5f = wb.create_sheet("DCX en Fiji")
    encabezado(w5f, ["Animal", "Grupo", "Imagen", "Labio", "Inferior / superior",
                     "Área ROI DCX (µm²)", "Mean ROI (sin corregir)", "Mean fondo (cuadrado al lado del labio)",
                     "MFI corregida = Mean ROI − Mean fondo", "Área DCX+ (µm²)", "Mean de los píxeles DCX+",
                     "Mean DCX+ − Mean fondo", "Señal DCX sobre el fondo por µm² de ROI", "Mean ROI tras Subtract Background (rolling 50)",
                     "% área DCX+ (umbral Triangle de Fiji)"],
               [11, 9, 14, 7, 11, 12, 11, 12, 13, 11, 11, 11, 13, 13, 12])
    for an, ims in ELEGIDAS.items():
        for n in ims:
            for r in por[n]:
                k = r["labio"]
                roi, bgr, pos_, rb = (fj.get((n, k, t)) for t in ("ROI", "fondo", "DCXpos", "ROI_restafondo"))
                i = w5f.max_row + 1
                apos = float(pos_["area_um2"]) if pos_ else 0.0
                mpos = float(pos_["mean"]) if pos_ else float(bgr["mean"])
                w5f.append([an, grupo(an), n + ".vsi", "L" + k, f"='Por labio'!E{fila_labio[(n, k)]}",
                            round(float(roi["area_um2"]), 1), round(float(roi["mean"]), 1), round(float(bgr["mean"]), 1),
                            f"=G{i}-H{i}", round(apos, 1), round(mpos, 1), f"=K{i}-H{i}", f"=L{i}*J{i}/F{i}",
                            round(float(rb["mean"]), 1), round(float(rb["pct_area"]), 3)])
    n5 = w5f.max_row
    for row in w5f.iter_rows(min_row=2, max_row=n5):
        for c in row: c.font = F; c.border = Border(bottom=thin)
        for c in row[5:14]: c.number_format = "#,##0.0"
        row[14].number_format = "0.00"
    w5f.append([])
    notas = ["Todo se midió en Fiji (macro medir_dcx_olympus.ijm, en la carpeta fiji): cada .vsi se abrió con el plugin oficial de Olympus (Plugins > EvidentViewer > Viewer, versión 2.6.3); Split Channels, canal DCX, ROI de cada labio cargada en el ROI Manager, Analyze > Measure (Set Measurements: Area, Mean gray value, Integrated density, Min & max, Area fraction, Display label).",
             "Abriendo las imágenes con el Viewer de Olympus o con Bio-Formats, Fiji da exactamente los mismos valores (750 de 750 mediciones), y también coinciden con el programa anterior: el signo negativo de la MFI corregida no depende del programa ni del lector.",
             "Señal DCX sobre el fondo por µm² = (Mean DCX+ − Mean fondo) × Área DCX+ / Área ROI: es la densidad integrada corregida (CTCF) de la señal DCX, dividida por el área de la ROI. Es positiva y sigue a las neuronas DCX+ contadas (r = 0,82 entre animales).",
             "% área DCX+ (Triangle): umbral automático de Fiji sobre la imagen con Subtract Background; es la variable principal del protocolo medida enteramente en Fiji (r = 0,91 con las neuronas DCX+)."]
    for t in notas:
        w5f.append([t]); w5f.cell(row=w5f.max_row, column=1).font = F

    # ---------- hoja 3e: DCX en Fiji por animal ----------
    w5g = wb.create_sheet("DCX en Fiji por animal")
    encabezado(w5g, ["Animal", "Grupo", "Labios", "Mean ROI (sin corregir)", "MFI corregida (protocolo)",
                     "Mean DCX+ − Mean fondo", "Señal DCX sobre el fondo por µm²", "Mean tras Subtract Background",
                     "% área DCX+ (Triangle)"], [11, 9, 7, 12, 12, 12, 12, 12, 11])
    FA = f"'DCX en Fiji'!$A$2:$A${n5}"
    for an in ELEGIDAS:
        i = w5g.max_row + 1
        av = lambda col: f"=AVERAGEIFS('DCX en Fiji'!${col}$2:${col}${n5},{FA},A{i})"
        w5g.append([an, grupo(an), f"=COUNTIFS({FA},A{i})", av("G"), av("I"), av("L"), av("M"), av("N"), av("O")])
    n6 = w5g.max_row
    w5g.append([])
    w5g.append(["Media por grupo", "", "", ])
    GA = f"$B$2:$B${n6}"
    for gr in ("Control", "Adulto", "Juvenil"):
        i = w5g.max_row + 1
        w5g.append([gr, "", ""] + [f"=AVERAGEIFS({c}$2:{c}${n6},{GA},\"{gr}\")" for c in "DEFGHI"])
    for row in w5g.iter_rows(min_row=2):
        for c in row:
            c.font = F
        for c in row[3:8]: c.number_format = "#,##0.0"
        if len(row) > 8: row[8].number_format = "0.00"

    # ---------- hoja 4: imágenes revisadas ----------
    w4 = wb.create_sheet("Imágenes revisadas")
    encabezado(w4, ["Animal", "Imagen (20x)", "¿Elegida?", "Motivo si no se eligió"], [11, 14, 9, 55])
    PX = px_um()
    for an, ns in animales().items():
        for n in ns:
            if PX[n] != 0.65:
                continue
            el = n in ELEGIDAS[an]
            w4.append([an, n + ".vsi", "sí" if el else "no", "" if el else DESCARTE.get(n, "menos clara que las elegidas")])
    for row in w4.iter_rows(min_row=2):
        for c in row: c.font = F

    # ---------- hoja 5: método ----------
    w5 = wb.create_sheet("Método")
    w5.column_dimensions["A"].width = 120
    texto = open(os.path.join(AQUI, "metodo.txt"), encoding="utf-8").read().split("\n")
    for t in texto:
        w5.append([t])
    for row in w5.iter_rows():
        for c in row:
            c.font = FB if c.value and c.value.isupper() else F
            c.alignment = Alignment(wrap_text=True, vertical="top")

    wb.move_sheet("Método", offset=-(len(wb.sheetnames) - 1))
    out = os.path.join(RES, "Cuantificacion IHC MELANIE.xlsx")
    wb.save(out)
    print(out, n1 - 1, "filas por labio,", n2 - 1, "imágenes")


if __name__ == "__main__":
    main()
