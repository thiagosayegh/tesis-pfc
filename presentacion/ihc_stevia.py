# IHC control vs. stevia (valores de Sol, 27 nov. 2026): verifica su ANOVA de una vía + Tukey
# y dibuja los gráficos de la diapositiva "Neurogénesis: control y stevia" con el estilo de los de la tesina.
# Datos: hoja "promedio densidades" de "IHC stevia -Thiago.xlsx" (promedio de los dos labios por animal; C3R2 sin labio inferior).
import sys
import numpy as np
import openpyxl
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

xlsx = sys.argv[1]
ws = openpyxl.load_workbook(xlsx, data_only=True)["promedio densidades"]
filas = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
ORDEN = ("Control", "Stevia juvenil", "Stevia adulta")
datos = {}
for col, nombre in ((4, "DCX"), (7, "Ki67")):
    datos[nombre] = {g: np.array([r[col] for r in filas if r[0] == g and r[col] is not None], float) for g in ORDEN}

for m, d in datos.items():
    F, p = stats.f_oneway(*d.values())
    gl2 = sum(len(v) for v in d.values()) - len(d)
    print(f"\n{m}: F(2, {gl2}) = {F:.3f}; p = {p:.6f}")
    for g, v in d.items():
        print(f"  {g}: n = {len(v)}, media = {v.mean():.1f}, DE = {v.std(ddof=1):.1f}, SEM = {v.std(ddof=1)/np.sqrt(len(v)):.1f}")
    y = np.concatenate(list(d.values())); grupos = np.concatenate([[g] * len(v) for g, v in d.items()])
    print(pairwise_tukeyhsd(y, grupos))
    res = np.concatenate([v - v.mean() for v in d.values()])
    print(f"  Shapiro-Wilk residuos p = {stats.shapiro(res).pvalue:.3f}; Brown-Forsythe p = {stats.levene(*d.values(), center='median').pvalue:.3f}")

# --- gráficos (estilo de los de la tesina: barras, media ± SEM, Arial negrita)
plt.rcParams.update({"font.family": "Arial", "font.weight": "bold", "axes.linewidth": 2.2})
COLOR = {"Control": (0, 0, 1), "Stevia juvenil": (0, 150 / 255, 0), "Stevia adulta": (0, 150 / 255, 0)}
ROT = {"Control": "Control", "Stevia juvenil": "Stevia\njuvenil", "Stevia adulta": "Stevia\nadulta"}
for m, d, ylab, corchetes in (
        ("DCX", datos["DCX"], "Células DCX$^{+}$/mm$^{2}$", ((0, 1, "**"), (1, 2, "***"))),
        ("Ki67", datos["Ki67"], "Células Ki67$^{+}$/mm$^{2}$", ())):
    fig, ax = plt.subplots(figsize=(3.9, 3.75), dpi=200)
    medias = [d[g].mean() for g in ORDEN]; sem = [d[g].std(ddof=1) / np.sqrt(len(d[g])) for g in ORDEN]
    x = np.arange(3)
    ax.bar(x, medias, 0.62, color=[COLOR[g] for g in ORDEN], edgecolor="black", linewidth=1.2, zorder=2)
    ax.errorbar(x, medias, yerr=[np.zeros(3), sem], fmt="none", ecolor="black", elinewidth=2.2, capsize=7, capthick=2.2, zorder=3)
    tope = max(mm + s for mm, s in zip(medias, sem))
    for k, (a, b, est) in enumerate(corchetes):
        h = tope * (1.08 + 0.14 * k)
        ax.plot([a, a, b, b], [h - tope * 0.03, h, h, h - tope * 0.03], color="black", lw=1.8)
        ax.text((a + b) / 2, h, est, ha="center", va="bottom", fontsize=15, fontweight="bold")
    ax.set_xticks(x, [ROT[g] for g in ORDEN], fontsize=12)
    ax.set_ylabel(ylab, fontsize=14, fontweight="normal")
    ax.tick_params(width=2.2, length=6, labelsize=12)
    ax.set_ylim(0, tope * (1.45 if corchetes else 1.25))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".")))
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"img/ihc_stevia_{m.lower()}.png", transparent=False, facecolor="white")
    print("img/ihc_stevia_%s.png" % m.lower())
