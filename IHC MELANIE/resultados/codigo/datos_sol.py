"""Excel final para Sol: solo la tabla que pide el "Protocolo de cuantificación en Fiji" (punto D),
un renglón por imagen y labio, y el promedio por animal. Sin estadística ni comparaciones."""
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

med = {(r["imagen"], str(int(float(r["labio"])))): r for r in csv.DictReader(open(os.path.join(AQUI, "medidas.csv"), encoding="utf-8"))}
fj = {(r["imagen"], r["labio"], r["medida"]): r for r in csv.DictReader(open(os.path.join(RES, "fiji", "medidas_fiji_olympus.csv"), encoding="utf-8"))}
# Pedido de Sol (19 nov. 2026): todo medido solo en la capa granular por encima de la zona subgranular
# (GCL sin la franja de 30 µm del lado del hilus): conteos de sol_v2.py y DCX medido en Fiji en esa ROI
sola = {(r["imagen"], r["labio"]): r for r in csv.DictReader(open(os.path.join(AQUI, "sol_v2.csv"), encoding="utf-8"))}
fjs = {(r["imagen"], r["labio"], r["medida"]): r for r in csv.DictReader(open(os.path.join(RES, "fiji", "medidas_fiji_gclsola.csv"), encoding="utf-8"))}


def mascara(n, k, tipo):
    return np.array(Image.open(os.path.join(RES, "fiji", "mascaras", "%s_L%s_%s.tif" % (n, k, tipo)))) > 0


def lado_ml(n, k):
    """posición x de la capa molecular respecto del labio (negativo = la ML está a la izquierda)"""
    g, d = mascara(n, k, "gcl"), mascara(n, k, "dcx")
    xs = np.nonzero(d & ~g)[1]
    return xs.mean() - np.nonzero(g)[1].mean() if len(xs) else 0.0


def nombres(n, ks):
    """labio inferior = el de la izquierda de la imagen (Sol)"""
    if len(ks) == 2:
        xs = [np.nonzero(mascara(n, k, "gcl"))[1].mean() for k in ks]
        if abs(xs[0] - xs[1]) >= 40:
            izq = 0 if xs[0] < xs[1] else 1
        else:  # labios uno arriba del otro: el que tiene la capa molecular más hacia la izquierda
            izq = 0 if lado_ml(n, ks[0]) < lado_ml(n, ks[1]) else 1
        return {ks[izq]: "inferior", ks[1 - izq]: "superior"}
    k = ks[0]  # un solo labio: capa molecular a la izquierda = labio izquierdo
    return {k: "inferior" if lado_ml(n, k) < 0 else "superior"}


def filas():
    """una fila por labio real (sin las bandas de CA3) de las imágenes elegidas"""
    out = []
    for an, ims in ELEGIDAS.items():
        for n in ims:
            ks = sorted([k for (i, k) in med if i == n and k != "0" and (n, k) not in CA3], key=int)
            if not ks:
                continue
            nom = nombres(n, ks)
            for k in sorted(ks, key=lambda k: nom[k]):
                s = sola[(n, k)]
                bg = fj[(n, k, "fondo")]
                out.append(dict(animal=an, imagen=n, k=k, labio=nom[k], area=float(s["area_gclsola_um2"]),
                                pcna=int(s["pcna_gclsola"]), dcx=int(s["dcx_gclsola"]),
                                frac=float(fjs[(n, k, "GCLsola_restafondo")]["pct_area"]),
                                mean=float(fjs[(n, k, "GCLsola")]["mean"]), bg=float(bg["mean"])))
    return out


def grupo(a):
    return "Control" if a.startswith("C") else ("Adultos" if a.startswith("Adultos") else "Juveniles")


if __name__ == "__main__":
    F = Font(name="Arial", size=10); FW = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    HEAD = PatternFill("solid", fgColor="305496"); thin = Side(style="thin", color="BFBFBF")

    def encabezado(ws, cols, anchos, congelar):
        ws.append(cols)
        for j, w in enumerate(anchos, 1):
            c = ws.cell(row=1, column=j); c.font = FW; c.fill = HEAD
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            ws.column_dimensions[get_column_letter(j)].width = w
        ws.row_dimensions[1].height = 40
        ws.freeze_panes = congelar

    wb = Workbook()
    w1 = wb.active; w1.title = "Por imagen"
    encabezado(w1, ["Animal", "Imagen", "Labio", "Area ROI (µm²)", "PCNA+ cells", "PCNA+ cells/mm²",
                    "DCX+ cells", "DCX+ cells/mm²", "DCX Area Fraction (%)", "DCX Mean", "Background", "Corrected DCX MFI"],
               [11, 15, 10, 13, 9, 11, 9, 11, 11, 10, 11, 11], "D2")
    for f in filas():
        i = w1.max_row + 1
        w1.append([f["animal"], f["imagen"] + ".vsi", f["labio"], round(f["area"], 1),
                   f["pcna"], f"=E{i}/D{i}*1000000", f["dcx"], f"=G{i}/D{i}*1000000",
                   round(f["frac"], 2), round(f["mean"], 1), round(f["bg"], 1), f"=J{i}-K{i}"])
    n1 = w1.max_row
    fmt1 = {4: "#,##0.0", 6: "0.0", 8: "0.0", 9: "0.00", 10: "#,##0.0", 11: "#,##0.0", 12: "#,##0.0"}
    for row in w1.iter_rows(min_row=2, max_row=n1):
        for c in row:
            c.font = F; c.border = Border(bottom=thin)
            if c.column in fmt1: c.number_format = fmt1[c.column]
    w1.auto_filter.ref = f"A1:L{n1}"

    # promedio por animal y labio (el animal es la unidad experimental: promedio de sus imágenes)
    w2 = wb.create_sheet("Promedio por animal")
    vars_ = [("Area ROI (µm²)", "D"), ("PCNA+ cells/mm²", "F"), ("DCX+ cells/mm²", "H"), ("DCX Area Fraction (%)", "I"),
             ("DCX Mean", "J"), ("Background", "K"), ("Corrected DCX MFI", "L")]
    encabezado(w2, ["Animal", "Grupo", "Labio", "Imágenes"] + [v for v, _ in vars_], [11, 11, 10, 9, 13, 11, 11, 11, 10, 11, 11], "E2")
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
