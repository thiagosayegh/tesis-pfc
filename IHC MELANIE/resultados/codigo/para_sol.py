"""Excel simple para Sol: tabla del protocolo por imagen y labio, promedio por animal, resumen por grupo
y comparación con la tesis (sacarosa vs. control)."""
import os, sys, csv
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
sys.path.insert(0, os.path.dirname(__file__))
import json
ELEGIDAS = json.load(open(os.path.join(os.path.dirname(__file__), "elegidas2.json"), encoding="utf-8"))
_S = json.load(open(os.path.join(os.path.dirname(__file__), "seleccion2.json"), encoding="utf-8"))

AQUI = os.path.dirname(__file__)
RES = r"C:/Users/Thiago/tesis-pfc/IHC MELANIE/resultados"
OUT = os.path.join(RES, "IHC stevia - resultados.xlsx")

# medidas por labio (programa: ROI, conteos, inferior/superior) + Fiji (Viewer de Olympus: DCX)
med = {(r["imagen"], r["labio"]): r for r in csv.DictReader(open(os.path.join(AQUI, "medidas.csv"), encoding="utf-8"))}
fj = {}
for r in csv.DictReader(open(os.path.join(RES, "fiji", "medidas_fiji_olympus.csv"), encoding="utf-8")):
    fj[(r["imagen"], r["labio"], r["medida"])] = r

# centroides en x para nombrar los labios: con dos labios, el de la izquierda es el inferior (Sol)
import medir as M
from ets import leer
from PIL import Image


def nombres_labios(n, filas):
    if len(filas) == 2:
        xs = []
        for r in filas:
            m = np.array(Image.open(os.path.join(RES, "fiji", "mascaras", "%s_L%s_gcl.tif" % (n, r["labio"])))) > 0
            xs.append(np.nonzero(m)[1].mean())
        if abs(xs[0] - xs[1]) < 40:
            return {filas[0]["labio"]: "sin asignar", filas[1]["labio"]: "sin asignar"}
        izq = 0 if xs[0] < xs[1] else 1
        return {filas[izq]["labio"]: "inferior", filas[1 - izq]["labio"]: "superior"}
    out = {}
    for r in filas:
        if r["labio_nombre"] != "a confirmar":
            out[r["labio"]] = r["labio_nombre"]; continue
        # un solo labio: la capa molecular a la izquierda = labio izquierdo = inferior
        g = np.array(Image.open(os.path.join(RES, "fiji", "mascaras", "%s_L%s_gcl.tif" % (n, r["labio"])))) > 0
        d = np.array(Image.open(os.path.join(RES, "fiji", "mascaras", "%s_L%s_dcx.tif" % (n, r["labio"])))) > 0
        mlx = np.nonzero(d & ~g)[1]
        out[r["labio"]] = ("inferior" if mlx.mean() < np.nonzero(g)[1].mean() else "superior") if len(mlx) else "sin asignar"
    return out


def grupo(a):
    return "Control" if a.startswith("C") else ("Stevia adulto" if a.startswith("Adultos") else "Stevia juvenil")


F = Font(name="Arial", size=10); FB = Font(name="Arial", size=10, bold=True); FW = Font(name="Arial", size=10, bold=True, color="FFFFFF")
FT = Font(name="Arial", size=12, bold=True)
HEAD = PatternFill("solid", fgColor="305496"); GRIS = PatternFill("solid", fgColor="F2F2F2")
thin = Side(style="thin", color="BFBFBF")


def encabezado(ws, fila, cols, anchos=None):
    for j, t in enumerate(cols, 1):
        c = ws.cell(row=fila, column=j, value=t); c.font = FW; c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        if anchos: ws.column_dimensions[get_column_letter(j)].width = anchos[j - 1]
    ws.row_dimensions[fila].height = 42


def estilo(ws, r0, r1, c1, fmts):
    for row in ws.iter_rows(min_row=r0, max_row=r1, max_col=c1):
        for c in row:
            c.font = F; c.border = Border(bottom=thin)
            if c.column in fmts: c.number_format = fmts[c.column]


wb = Workbook()

# ---------------- Por imagen (tabla del protocolo, un renglón por labio) ----------------
w1 = wb.active; w1.title = "Por imagen"
cols1 = ["Animal", "Grupo", "Imagen", "Labio", "Área ROI GCL/SGZ (µm²)", "PCNA+ (n)", "PCNA+ / mm²",
         "Neuronas DCX+ (n)", "Neuronas DCX+ / mm²", "PCNA+/DCX+ (n)", "PCNA+/DCX+ / mm²",
         "Área ROI DCX: GCL/SGZ + capa molecular (µm²)", "DCX Area Fraction (%)", "DCX Mean (gris)", "Background (gris)", "Corrected DCX MFI",
         "Incluido", "Motivo de exclusión"]
encabezado(w1, 1, cols1, [11, 13, 15, 10, 12, 9, 10, 10, 11, 10, 11, 14, 11, 11, 11, 11, 9, 40])
# bandas que no son giro dentado: capa piramidal de CA3 (revisadas en la foto a 10x del mismo corte)
import pandas as _pd
_m = _pd.read_csv(os.path.join(AQUI, "medidas.csv"))
CA3 = {}
for _n, _k in _S["CA3"]:
    _r = _m[(_m.imagen == _n) & (_m.labio == int(_k))]
    CA3[(_n, _k)] = ("capa piramidal de CA3, no es giro dentado (sin células DCX+; ver foto a 10x)" if len(_r) and _r.dcx_celulas.iloc[0] <= 2
                     else "probable capa piramidal de CA3, no es giro dentado (ver foto a 10x)")
GRIS_EXC = PatternFill("solid", fgColor="E7E6E6")
w1.freeze_panes = "E2"
excl_filas = []
for an, ims in ELEGIDAS.items():
    for n in ims:
        filas = sorted([r for (i, k), r in med.items() if i == n], key=lambda r: int(r["labio"]))
        nom = nombres_labios(n, filas)
        for r in filas:
            k = r["labio"]; i = w1.max_row + 1
            roi, bg, rb = fj[(n, k, "ROI")], fj[(n, k, "fondo")], fj[(n, k, "ROI_restafondo")]
            w1.append([an, grupo(an), n, nom[k], round(float(r["area_um2"]), 1),
                       int(r["rfp_brillantes"]), f"=F{i}/E{i}*1000000",
                       int(r["dcx_celulas"]), f"=H{i}/E{i}*1000000",
                       int(r["dobles"]), f"=J{i}/E{i}*1000000",
                       round(float(roi["area_um2"]), 1), round(float(rb["pct_area"]), 2),
                       round(float(roi["mean"]), 1), round(float(bg["mean"]), 1), f"=N{i}-O{i}",
                       "no" if (n, k) in CA3 else "sí", CA3.get((n, k), "")])
            excl_filas.append(i) if (n, k) in CA3 else None
n1 = w1.max_row
estilo(w1, 2, n1, 18, {5: "#,##0", 7: "0.0", 9: "0.0", 11: "0.0", 12: "#,##0", 13: "0.00", 14: "#,##0", 15: "#,##0", 16: "#,##0"})
w1.auto_filter.ref = f"A1:R{n1}"
for _i in excl_filas:
    for _c in range(1, 19): w1.cell(row=_i, column=_c).fill = GRIS_EXC

# ---------------- Por animal ----------------
w2 = wb.create_sheet("Por animal")
vars2 = [("PCNA+ / mm²", "G"), ("Neuronas DCX+ / mm²", "I"), ("PCNA+/DCX+ / mm²", "K"),
         ("DCX Area Fraction (%)", "M"), ("DCX Mean (gris)", "N"), ("Background (gris)", "O"), ("Corrected DCX MFI", "P")]
encabezado(w2, 1, ["Animal", "Grupo", "Labios medidos"] + [v for v, _ in vars2], [11, 13, 9, 11, 11, 11, 11, 11, 11, 11])
A1 = f"'Por imagen'!$A$2:$A${n1}"
Q1 = f"'Por imagen'!$Q$2:$Q${n1}"
filas_grupo = {}
for an in ELEGIDAS:
    i = w2.max_row + 1
    filas_grupo.setdefault(grupo(an), []).append(i)
    w2.append([an, grupo(an), f"=COUNTIFS({A1},A{i},{Q1},\"sí\")"] +
              [f"=AVERAGEIFS('Por imagen'!${c}$2:${c}${n1},{A1},A{i},{Q1},\"sí\")" for _, c in vars2])
n2 = w2.max_row
estilo(w2, 2, n2, 10, {4: "0.0", 5: "0.0", 6: "0.0", 7: "0.00", 8: "#,##0", 9: "#,##0", 10: "#,##0"})
w2.cell(row=n2 + 2, column=1, value="Cada animal es el promedio de sus labios incluidos (en 5 imágenes; 4 en Adultos 5, Adultos 6 y C3R2). No entran las bandas excluidas en 'Por imagen' (capa piramidal de CA3).").font = F

# ---------------- Por animal y labio ----------------
w3 = wb.create_sheet("Por animal y labio")
vars3 = [("PCNA+ / mm²", "G"), ("Neuronas DCX+ / mm²", "I"), ("DCX Area Fraction (%)", "M"), ("Corrected DCX MFI", "P")]
hdr = ["Animal", "Grupo"]
for lb in ("inferior", "superior"):
    hdr += [f"{v} — labio {lb}" for v, _ in vars3]
encabezado(w3, 1, hdr, [11, 13] + [12] * 8)
D1 = f"'Por imagen'!$D$2:$D${n1}"
for an in ELEGIDAS:
    i = w3.max_row + 1
    row = [an, grupo(an)]
    for lb in ("inferior", "superior"):
        row += [f"=IFERROR(AVERAGEIFS('Por imagen'!${c}$2:${c}${n1},{A1},A{i},{D1},\"{lb}\",{Q1},\"sí\"),\"\")" for _, c in vars3]
    w3.append(row)
n3 = w3.max_row
estilo(w3, 2, n3, 10, {3: "0.0", 4: "0.0", 5: "0.00", 6: "#,##0", 7: "0.0", 8: "0.0", 9: "0.00", 10: "#,##0"})
w3.cell(row=n3 + 2, column=1, value="Labio inferior = el de la izquierda de la imagen. En 1 imagen (20260828_019, Adultos 5) los labios están uno arriba del otro y no se asignaron.").font = F

# ---------------- Resumen por grupo ----------------
w4 = wb.create_sheet("Resumen")
w4.column_dimensions["A"].width = 26
for col in "BCDEFGHIJ": w4.column_dimensions[col].width = 13
w4["A1"] = "IHC del GD: control y stevia (juvenil y adulto)"; w4["A1"].font = FT
w4["A2"] = "Media ± SEM de los animales de cada grupo (el animal es la unidad experimental). p: prueba t de Welch contra el control."; w4["A2"].font = F
encabezado(w4, 4, ["Variable", "Control media", "Control SEM", "Stevia adulto media", "Stevia adulto SEM", "p vs. control",
                   "Stevia juvenil media", "Stevia juvenil SEM", "p vs. control"])
rg = {g: (min(v), max(v)) for g, v in filas_grupo.items()}
col_animal = {"PCNA+ / mm²": "D", "Neuronas DCX+ / mm²": "E", "PCNA+/DCX+ / mm²": "F", "DCX Area Fraction (%)": "G",
              "DCX Mean (gris)": "H", "Background (gris)": "I", "Corrected DCX MFI": "J"}
fila_res = {}
for v, c in col_animal.items():
    i = w4.max_row + 1; fila_res[v] = i
    rng = {g: f"'Por animal'!{c}{a}:{c}{b}" for g, (a, b) in rg.items()}
    m = lambda g: f"=AVERAGE({rng[g]})"
    s = lambda g: f"=_xlfn.STDEV.S({rng[g]})/SQRT(COUNT({rng[g]}))"
    w4.append([v, m("Control"), s("Control"), m("Stevia adulto"), s("Stevia adulto"), f"=_xlfn.T.TEST({rng['Stevia adulto']},{rng['Control']},2,3)",
               m("Stevia juvenil"), s("Stevia juvenil"), f"=_xlfn.T.TEST({rng['Stevia juvenil']},{rng['Control']},2,3)"])
r_fin = w4.max_row
estilo(w4, 5, r_fin, 9, {})
for r in range(5, r_fin + 1):
    for c in (2, 3, 4, 5, 7, 8): w4.cell(row=r, column=c).number_format = "#,##0.0"
    for c in (6, 9): w4.cell(row=r, column=c).number_format = "0.000"
    w4.cell(row=r, column=1).font = FB
w4.cell(row=r_fin + 1, column=1, value="n animales").font = FB
w4.cell(row=r_fin + 1, column=2, value=f"=COUNT('Por animal'!D{rg['Control'][0]}:D{rg['Control'][1]})")
w4.cell(row=r_fin + 1, column=4, value=f"=COUNT('Por animal'!D{rg['Stevia adulto'][0]}:D{rg['Stevia adulto'][1]})")
w4.cell(row=r_fin + 1, column=7, value=f"=COUNT('Por animal'!D{rg['Stevia juvenil'][0]}:D{rg['Stevia juvenil'][1]})")
for c in (2, 4, 7): w4.cell(row=r_fin + 1, column=c).font = F

# ---------------- Comparación con la tesis ----------------
fila = r_fin + 4
w4.cell(row=fila, column=1, value="Comparación con la tesis (cada tratamiento como % de su control)").font = FT
w4.cell(row=fila + 1, column=1, value="Los valores absolutos no se comparan entre experimentos: en la tesis se contó a mano en un área fija de la SGZ; acá, en toda la GCL/SGZ de cada labio. Por eso cada tratamiento se expresa como % de su propio control.").font = F
encabezado(w4, fila + 3, ["Variable", "Tesis: control juvenil", "Tesis: sacarosa juvenil", "Sacarosa juvenil (% control)",
                          "Tesis: control adulto", "Tesis: sacarosa adulto", "Sacarosa adulto (% control)",
                          "Stevia juvenil (% control)", "Stevia adulto (% control)"])
# medias de la tesis (20 cortes por grupo; Resultados inmucitoquimica/IHC_para_Prism_Grouped.xlsx)
tesis = {"PCNA+ / mm²": (2309.8, 1710.5, 1995.5, 1260.0), "Neuronas DCX+ / mm²": (8400.0, 7875.0, 7350.0, 9135.0),
         "PCNA+/DCX+ / mm²": (2205.0, 1260.0, 2310.0, 1470.0)}
for v, (cj, sj, ca, sa) in tesis.items():
    i = w4.max_row + 1
    fr = fila_res[v]
    w4.append([v, cj, sj, f"=C{i}/B{i}*100", ca, sa, f"=F{i}/E{i}*100", f"=G{fr}/B{fr}*100", f"=D{fr}/B{fr}*100"])
i = w4.max_row + 1; fr = fila_res["DCX Area Fraction (%)"]
w4.append(["DCX Area Fraction (%)", "no se midió", "", "", "", "", "", f"=G{fr}/B{fr}*100", f"=D{fr}/B{fr}*100"])
for r in range(fila + 4, w4.max_row + 1):
    for c in range(1, 10):
        cc = w4.cell(row=r, column=c); cc.font = FB if c == 1 else F; cc.border = Border(bottom=thin)
        if c in (2, 3, 5, 6): cc.number_format = "#,##0"
        if c in (4, 7, 8, 9): cc.number_format = "0"
w4.cell(row=w4.max_row + 1, column=1, value="Tesis: media de 20 cortes (4 animales × 5 cortes) por grupo. Stevia: media de los animales, como % de los 8 controles de esta tanda.").font = F

# ---- por labio: el superior tiene más DCX que el inferior y los grupos no tienen la misma proporción de cada uno ----
fila = w4.max_row + 3
w4.cell(row=fila, column=1, value="Por labio (comparación más justa: el labio superior tiene ~2 veces más DCX que el inferior, y los controles tienen más labios superiores)").font = FT
encabezado(w4, fila + 2, ["Variable", "Control media", "Control SEM", "Stevia adulto media", "Stevia adulto SEM", "p vs. control",
                          "Stevia juvenil media", "Stevia juvenil SEM", "p vs. control"])
cols_lab = {"inferior": {"PCNA+ / mm²": "C", "Neuronas DCX+ / mm²": "D", "DCX Area Fraction (%)": "E"},
            "superior": {"PCNA+ / mm²": "G", "Neuronas DCX+ / mm²": "H", "DCX Area Fraction (%)": "I"}}
for lb, dd in cols_lab.items():
    for v, c in dd.items():
        rng = {g: f"'Por animal y labio'!{c}{a}:{c}{b}" for g, (a, b) in rg.items()}
        m = lambda g: f"=AVERAGE({rng[g]})"
        s_ = lambda g: f"=_xlfn.STDEV.S({rng[g]})/SQRT(COUNT({rng[g]}))"
        w4.append([f"{v} — labio {lb}", m("Control"), s_("Control"), m("Stevia adulto"), s_("Stevia adulto"),
                   f"=_xlfn.T.TEST({rng['Stevia adulto']},{rng['Control']},2,3)", m("Stevia juvenil"), s_("Stevia juvenil"),
                   f"=_xlfn.T.TEST({rng['Stevia juvenil']},{rng['Control']},2,3)"])
        r = w4.max_row
        for cc in range(1, 10):
            x = w4.cell(row=r, column=cc); x.font = FB if cc == 1 else F; x.border = Border(bottom=thin)
            x.number_format = "0.000" if cc in (6, 9) else "#,##0.0"
w4.cell(row=w4.max_row + 1, column=1, value="Cada animal aporta el promedio de sus labios de ese tipo.").font = F

# ---------------- Notas ----------------
w5 = wb.create_sheet("Notas")
w5.column_dimensions["A"].width = 130
notas = [
    ("CÓMO SE HIZO", True),
    ("Protocolo: \"Protocolo de cuantificación en Fiji\". Imágenes de 20x (objetivo UPLSAPO 20x, Olympus IX81-DSU; 0,65 µm/píxel; exposición DAPI 0,03 s, PCNA 0,3 s, DCX 3 s, igual en todas). 5 imágenes por animal, las más claras (4 en Adultos 5, Adultos 6 y C3R2).", False),
    ("Imágenes abiertas en Fiji con el plugin de Olympus (Plugins > EvidentViewer > Viewer) y separadas por canal (Split Channels): C1 DAPI, C2 PCNA, C3 DCX.", False),
    ("ROI de cada labio por separado. PCNA y neuronas DCX+: GCL + SGZ (franja de 25 µm del lado del hilus). DCX (área e intensidad): GCL + SGZ + 100 µm de capa molecular, como en la figura del protocolo. Las ROI se trazaron sobre el DAPI con el mismo criterio en todas las imágenes; se ven en la carpeta \"superposiciones\".", False),
    ("Labio inferior = el de la izquierda de la imagen.", False),
    ("Se excluyeron las bandas que la delimitación automática tomó como labio pero son la capa piramidal de CA3, que entra en el hilus: son más finas, no tienen células DCX+ y en la foto a 10x del mismo corte se ve que siguen el arco de CA3. En esas imágenes el labio inferior real queda fuera del campo de 20x. Figuran en gris en 'Por imagen' y no entran en los promedios.", False),
    ("PCNA+: se contaron los núcleos muy brillantes (al menos 2,5 veces la intensidad de sus vecinos).", False),
    ("Neuronas DCX+: somas DCX+ dentro de la GCL/SGZ. Densidad = n / área de la ROI × 10⁶.", False),
    ("DCX Area Fraction: Analyze > Measure con un umbral automático de Fiji (Triangle), el mismo método en todas las imágenes, después de Process > Subtract Background.", False),
    ("DCX Mean y Background: Mean gray value de la ROI y de una región sin señal de 40 µm al lado de cada labio. Corrected DCX MFI = DCX Mean − Background.", False),
    ("Por animal: promedio de sus imágenes.", False),
    ("", False),
    ("PARA TENER EN CUENTA", True),
    ("La Corrected DCX MFI dio negativa en casi todos los labios: la región de fondo, al lado del labio, quedó más brillante que la ROI. El campo del microscopio está más iluminado en el centro, donde suele caer el fondo, que en los bordes, adonde llegan los labios, y la señal DCX ocupa solo ~2–7 % de la ROI. Igual ordena los grupos como las otras variables de DCX (juvenil > adulto > control). No sé si hay que tomar el fondo de otra manera.", False),
    ("PCNA: en estas imágenes el canal marca débilmente todos los núcleos granulares y se ven pocos núcleos muy brillantes: 2 de cada 3 labios dan 0 (~1 por imagen, contra ~20 en las imágenes de la tesis). No es esperable biológicamente: en la SGZ de ratas jóvenes hay células en proliferación en todos los cortes. Probablemente la marca de PCNA de esta tanda no funcionó como en la tesis; el conteo de PCNA+ y de PCNA+/DCX+ conviene tomarlo con cuidado.", False),
    ("Controles: 8 animales (C1R1 a C4R2), sin separar por edad.", False),
]
for t, b in notas:
    w5.append([t]); c = w5.cell(row=w5.max_row, column=1); c.font = FB if b else F; c.alignment = Alignment(wrap_text=True, vertical="top")

wb.move_sheet("Resumen", offset=-3)
wb.move_sheet("Notas", offset=-3)
wb.active = 0
wb.save(OUT)
print(OUT, n1 - 1, "labios")
