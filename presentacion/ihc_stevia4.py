# IHC control vs. stevia: los cuatro gráficos de la diapositiva "Neurogénesis: control y stevia" (pedido de Sol, 1 dic. 2026)
# y un Excel con los valores por animal, listo para pegar en Prism.
#   A Ki67+/mm² y B DCX+/mm²: valores de Sol (hoja "promedio densidades" de "IHC stevia -Thiago.xlsx").
#   C % de área DCX+ en la capa granular (sin la SGZ): versión final, "IHC MELANIE/resultados/IHC stevia - datos.xlsx".
#   D Ki67+/DCX+ por mm² en la SGZ: "IHC MELANIE/resultados/codigo/sgz_dobles.csv".
# Siempre el promedio de los dos labios por animal (C3R2, sin labio inferior, queda afuera). ANOVA de una vía + Tukey.
# Uso: python ihc_stevia4.py "<ruta a IHC stevia -Thiago.xlsx>"
import os, sys, csv
import numpy as np
import openpyxl
from openpyxl.styles import Font, Alignment
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(AQUI), "IHC MELANIE", "resultados")
ORDEN = ("Control", "Stevia juvenil", "Stevia adulta")


def grupo(a):
    return "Control" if a.startswith("C") else ("Stevia adulta" if a.startswith("Adultos") else "Stevia juvenil")


def por_animal(filas, valor):
    al = {}
    for f in filas:
        v = valor(f)
        if v is not None:
            al.setdefault((f["animal"], f["labio"]), []).append(v)
    an = {}
    for (a, _), v in al.items():
        an.setdefault(a, []).append(np.mean(v))
    return {g: [(a, float(np.mean(v))) for a, v in sorted(an.items()) if grupo(a) == g and len(v) == 2] for g in ORDEN}


# A y B: valores de Sol
ws = openpyxl.load_workbook(sys.argv[1], data_only=True)["promedio densidades"]
filas = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
datos = {}
for col, nombre in ((7, "Ki67"), (4, "DCX")):
    datos[nombre] = {g: [(r[1], float(r[col])) for r in filas if r[0] == g and r[col] is not None] for g in ORDEN}

# C: % de área DCX+ (capa granular sola)
ws = openpyxl.load_workbook(os.path.join(RES, "IHC stevia - datos.xlsx"), data_only=True)["Por imagen"]
enc = [c.value for c in ws[1]]
filas = [dict(zip(enc, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
for f in filas:
    f["animal"], f["labio"] = f["Animal"], f["Labio"]
datos["Area"] = por_animal(filas, lambda f: float(f["DCX Area Fraction (%)"]))

# D: Ki67+/DCX+ por mm² en la SGZ (labio inferior/superior tomado de la versión que analizó Sol)
filas = list(csv.DictReader(open(os.path.join(RES, "codigo", "sgz_dobles.csv"), encoding="utf-8")))
ws = openpyxl.load_workbook(os.path.join(RES, "versiones anteriores", "IHC stevia - datos (capa granular + subgranular).xlsx"),
                            data_only=True)["Por imagen"]
nombre = [(r[1].replace(".vsi", ""), r[3], r[2]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
for f in filas:
    c = [lb for im, ar, lb in nombre if im == f["imagen"] and abs(ar - float(f["area_roi_um2"])) < 2]
    assert len(c) == 1, f
    f["labio"] = c[0]
datos["Dobles"] = por_animal(filas, lambda f: int(f["dobles_sgz"]) / float(f["area_sgz_um2"]) * 1e6
                             if float(f["area_sgz_um2"]) > 0 else None)


def estrellas(p):
    return "****" if p < 0.0001 else "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


INFO = {"Ki67": ("Células Ki67$^{+}$/mm$^{2}$", "Ki67+ por mm² (zona del recuento)", 0),
        "DCX": ("Células DCX$^{+}$/mm$^{2}$", "DCX+ por mm² (zona del recuento)", 0),
        "Area": ("Área DCX$^{+}$ (%)", "% de área DCX+ en la capa granular", 1),
        "Dobles": ("Células Ki67$^{+}$/DCX$^{+}$/mm$^{2}$", "Ki67+/DCX+ por mm² en la SGZ", 0)}
resultados = {}
for m, d in datos.items():
    v = {g: np.array([x for _, x in d[g]]) for g in ORDEN}
    F, p = stats.f_oneway(*v.values())
    gl2 = sum(len(x) for x in v.values()) - 3
    y = np.concatenate(list(v.values())); gr = np.concatenate([[g] * len(x) for g, x in v.items()])
    tk = {(r[0], r[1]): r[3] for r in pairwise_tukeyhsd(y, gr).summary().data[1:]}
    resultados[m] = (F, p, gl2, tk)
    print(f"\n{m}: F(2, {gl2}) = {F:.2f}; p = {p:.4f}")
    for g, x in v.items():
        print(f"  {g}: n = {len(x)}, media = {x.mean():.2f}, SEM = {x.std(ddof=1) / np.sqrt(len(x)):.2f}")
    for k, pp in tk.items():
        print(f"  Tukey {k[0]} vs {k[1]}: p = {pp:.4f}")

# --- gráficos (mismo estilo que ihc_stevia.py, un poco más chicos para que entren cuatro en fila)
plt.rcParams.update({"font.family": "Arial", "font.weight": "bold", "axes.linewidth": 2.2})
COLOR = {"Control": (0, 0, 1), "Stevia juvenil": (0, 150 / 255, 0), "Stevia adulta": (0, 150 / 255, 0)}
ROT = {"Control": "Control", "Stevia juvenil": "Stevia\njuvenil", "Stevia adulta": "Stevia\nadulto"}
IDX = {g: i for i, g in enumerate(ORDEN)}
for m, d in datos.items():
    ylab, _, dec = INFO[m]
    F, p, gl2, tk = resultados[m]
    corchetes = []
    if p < 0.05:
        for (a, b), pp in tk.items():
            if pp < 0.05:
                corchetes.append(tuple(sorted((IDX[a], IDX[b]))) + (estrellas(pp),))
        corchetes.sort(key=lambda c: c[1] - c[0])
    v = {g: np.array([x for _, x in d[g]]) for g in ORDEN}
    fig, ax = plt.subplots(figsize=(3.3, 3.5), dpi=200)
    medias = [v[g].mean() for g in ORDEN]; sem = [v[g].std(ddof=1) / np.sqrt(len(v[g])) for g in ORDEN]
    x = np.arange(3)
    ax.bar(x, medias, 0.62, color=[COLOR[g] for g in ORDEN], edgecolor="black", linewidth=1.2, zorder=2)
    ax.errorbar(x, medias, yerr=[np.zeros(3), sem], fmt="none", ecolor="black", elinewidth=2.2, capsize=7, capthick=2.2, zorder=3)
    tope = max(mm + s for mm, s in zip(medias, sem))
    for k, (a, b, est) in enumerate(corchetes):
        h = tope * (1.08 + 0.14 * k)
        ax.plot([a, a, b, b], [h - tope * 0.03, h, h, h - tope * 0.03], color="black", lw=1.8)
        ax.text((a + b) / 2, h, est, ha="center", va="bottom", fontsize=15, fontweight="bold")
    ax.set_xticks(x, [ROT[g] for g in ORDEN], fontsize=12)
    ax.set_ylabel(ylab, fontsize=13, fontweight="normal")
    ax.tick_params(width=2.2, length=6, labelsize=12)
    ax.set_ylim(0, tope * (1.45 if corchetes else 1.25))
    fmt = (lambda t, _: f"{t:,.0f}".replace(",", ".")) if dec == 0 else (lambda t, _: f"{t:.1f}".replace(".", ","))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(fmt))
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    salida = os.path.join(AQUI, "img", f"ihc_stevia4_{m.lower()}.png")
    fig.savefig(salida, facecolor="white")
    plt.close(fig)
    print(salida)

# --- Excel para Prism: una hoja por gráfico, columnas Control / Stevia juvenil / Stevia adulta (tabla de columnas)
wb = openpyxl.Workbook()
le = wb.active
le.title = "Léeme"
txt = ["IHC control vs. stevia: valores por animal para Prism (tabla de columnas: copiar las tres columnas con el encabezado).",
       "Cada valor es el promedio de los dos labios (inferior y superior) de cada animal; dentro de cada labio, el promedio de sus imágenes.",
       "C3R2 queda afuera porque no tiene labio inferior. n = 7 control, 6 stevia juvenil, 7 stevia adulta.",
       "Análisis: ANOVA de una vía + comparaciones múltiples de Tukey. Gráficos: media ± SEM.", ""]
for m, d in datos.items():
    F, p, gl2, tk = resultados[m]
    pt = "; ".join(f"{a} vs {b}: p = {pp:.4f}" for (a, b), pp in tk.items())
    txt.append(f"{INFO[m][1]}: F(2, {gl2}) = {F:.2f}; p = {p:.4f}. Tukey: {pt}.")
txt += ["", "Origen de los datos:",
        "A (Ki67) y B (DCX): hoja 'promedio densidades' del Excel de Sol 'IHC stevia -Thiago.xlsx' (zona del recuento: capa granular + SGZ).",
        "C (% de área DCX+): versión final, capa granular sin la SGZ (Fiji: Subtract Background y umbral automático Triangle).",
        "D (Ki67+/DCX+ en la SGZ): recuento de células doble positivas dentro de la SGZ.",
        "La hoja 'Animales' indica a qué animal corresponde cada valor."]
for i, t in enumerate(txt, 1):
    le.cell(i, 1, t)
le.column_dimensions["A"].width = 150
HOJAS = {"Ki67": "A Ki67", "DCX": "B DCX", "Area": "C % area DCX", "Dobles": "D Ki67-DCX SGZ"}
an = wb.create_sheet("Animales")
an.append(["Gráfico", "Grupo", "Animal", "Valor"])
for m, d in datos.items():
    ws = wb.create_sheet(HOJAS[m])
    for j, g in enumerate(ORDEN, 1):
        ws.cell(1, j, g).font = Font(bold=True)
        ws.column_dimensions[chr(64 + j)].width = 16
        for i, (a, x) in enumerate(d[g], 2):
            ws.cell(i, j, round(x, 3))
            an.append([HOJAS[m], g, a, round(x, 3)])
    ws.cell(1, 5, INFO[m][1]).font = Font(italic=True)
for c in "ABCD":
    an.column_dimensions[c].width = 18
salida = os.path.join(AQUI, "IHC stevia - valores por animal para Prism.xlsx")
wb.save(salida)
print(salida)
