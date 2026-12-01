"""Excel básico para Sol: la tabla del protocolo por imagen y labio, y el promedio por animal. Sin análisis."""
import os, csv, json
import numpy as np
from PIL import Image
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = r"C:/Users/Thiago/tesis-pfc/IHC MELANIE/resultados"
OUT = os.path.join(RES, "IHC stevia - datos.xlsx")
ELEGIDAS = json.load(open(os.path.join(AQUI, "elegidas2.json"), encoding="utf-8"))
CA3 = {tuple(x) for x in json.load(open(os.path.join(AQUI, "seleccion2.json"), encoding="utf-8"))["CA3"]}

med = {(r["imagen"], r["labio"]): r for r in csv.DictReader(open(os.path.join(AQUI, "medidas.csv"), encoding="utf-8"))}
fj = {(r["imagen"], r["labio"], r["medida"]): r for r in csv.DictReader(open(os.path.join(RES, "fiji", "medidas_fiji_olympus.csv"), encoding="utf-8"))}


def mascara(n, k, tipo):
    return np.array(Image.open(os.path.join(RES, "fiji", "mascaras", "%s_L%s_%s.tif" % (n, k, tipo)))) > 0


def lado_ml(n, k):
    """posición x de la capa molecular respecto del labio (negativo = la ML está a la izquierda)"""
    g, d = mascara(n, k, "gcl"), mascara(n, k, "dcx")
    xs = np.nonzero(d & ~g)[1]
    return xs.mean() - np.nonzero(g)[1].mean() if len(xs) else 0.0


def nombres(n, ks):
    """labio inferior = el de la izquierda de la imagen"""
    if len(ks) == 2:
        xs = [np.nonzero(mascara(n, k, "gcl"))[1].mean() for k in ks]
        if abs(xs[0] - xs[1]) >= 40:
            izq = 0 if xs[0] < xs[1] else 1
            return {ks[izq]: "inferior", ks[1 - izq]: "superior"}
        # labios uno arriba del otro: el que tiene la capa molecular más hacia la izquierda es el inferior
        a, b = lado_ml(n, ks[0]), lado_ml(n, ks[1])
        izq = 0 if a < b else 1
        return {ks[izq]: "inferior", ks[1 - izq]: "superior"}
    k = ks[0]
    return {k: "inferior" if lado_ml(n, k) < 0 else "superior"}


F = Font(name="Arial", size=10); FW = Font(name="Arial", size=10, bold=True, color="FFFFFF")
HEAD = PatternFill("solid", fgColor="305496"); thin = Side(style="thin", color="BFBFBF")


def encabezado(ws, cols, anchos):
    ws.append(cols)
    for j, w in enumerate(anchos, 1):
        c = ws.cell(row=1, column=j); c.font = FW; c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[1].height = 40
    ws.freeze_panes = "D2"


def grupo(a):
    return "Control" if a.startswith("C") else ("Adultos" if a.startswith("Adultos") else "Juveniles")


wb = Workbook()
w1 = wb.active; w1.title = "Por imagen"
encabezado(w1, ["Animal", "Imagen", "Labio", "Área ROI (µm²)", "PCNA+ (células)", "PCNA+ células/mm²",
                "DCX+ (neuronas)", "DCX+ neuronas/mm²", "Área ROI DCX (µm²)", "DCX Area Fraction (%)",
                "DCX Mean", "Background", "Corrected DCX MFI"],
           [11, 15, 10, 12, 10, 11, 10, 11, 12, 11, 10, 11, 11])
for an, ims in ELEGIDAS.items():
    for n in ims:
        ks = sorted([k for (i, k) in med if i == n and k != "0" and (n, k) not in CA3], key=int)
        if not ks:
            continue
        nom = nombres(n, ks)
        for k in sorted(ks, key=lambda k: nom[k]):
            r = med[(n, k)]; i = w1.max_row + 1
            roi, bg, rb = fj[(n, k, "ROI")], fj[(n, k, "fondo")], fj[(n, k, "ROI_restafondo")]
            w1.append([an, n + ".vsi", nom[k], round(float(r["area_um2"]), 1),
                       int(r["rfp_brillantes"]), f"=E{i}/D{i}*1000000",
                       int(r["dcx_celulas"]), f"=G{i}/D{i}*1000000",
                       round(float(roi["area_um2"]), 1), round(float(rb["pct_area"]), 2),
                       round(float(roi["mean"]), 1), round(float(bg["mean"]), 1), f"=K{i}-L{i}"])
n1 = w1.max_row
fmt1 = {4: "#,##0.0", 6: "0.0", 8: "0.0", 9: "#,##0.0", 10: "0.00", 11: "#,##0.0", 12: "#,##0.0", 13: "#,##0.0"}
for row in w1.iter_rows(min_row=2, max_row=n1):
    for c in row:
        c.font = F; c.border = Border(bottom=thin)
        if c.column in fmt1: c.number_format = fmt1[c.column]
w1.auto_filter.ref = f"A1:M{n1}"

# promedio por animal y labio (el animal es la unidad experimental: promedio de sus imágenes)
w2 = wb.create_sheet("Promedio por animal")
vars_ = [("Área ROI (µm²)", "D"), ("PCNA+ células/mm²", "F"), ("DCX+ neuronas/mm²", "H"), ("DCX Area Fraction (%)", "J"),
         ("DCX Mean", "K"), ("Background", "L"), ("Corrected DCX MFI", "M")]
encabezado(w2, ["Animal", "Grupo", "Labio", "Imágenes"] + [v for v, _ in vars_], [11, 11, 10, 9, 12, 11, 11, 11, 10, 11, 11])
A, C = f"'Por imagen'!$A$2:$A${n1}", f"'Por imagen'!$C$2:$C${n1}"
for an in ELEGIDAS:
    for lb in ("inferior", "superior"):
        i = w2.max_row + 1
        w2.append([an, grupo(an), lb, f"=COUNTIFS({A},A{i},{C},C{i})"] +
                  [f"=IFERROR(AVERAGEIFS('Por imagen'!${c}$2:${c}${n1},{A},A{i},{C},C{i}),\"\")" for _, c in vars_])
fmt2 = {5: "#,##0.0", 6: "0.0", 7: "0.0", 8: "0.00", 9: "#,##0.0", 10: "#,##0.0", 11: "#,##0.0"}
for row in w2.iter_rows(min_row=2, max_row=w2.max_row):
    for c in row:
        c.font = F; c.border = Border(bottom=thin)
        if c.column in fmt2: c.number_format = fmt2[c.column]

wb.save(OUT)
print(OUT, n1 - 1, "labios")
