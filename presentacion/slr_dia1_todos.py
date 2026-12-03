# SLR, fase de muestreo (día 1) con todos los animales juntos (pedido de Sol, 2 dic. 2026: la fase de muestreo es la misma
# en la d-SLR y en la s-SLR, así que no se separa por tarea).
#   Exploración total del día 1 (A1 + A2 + A3) y distancia recorrida por minuto.
#   ANOVA de dos vías edad × tratamiento (suma de cuadrados de tipo III) + Tukey dentro de cada edad (como en Prism:
#   cada media con las de su fila, con el error del modelo completo).
# Datos: datos/slr_por_animal.csv (117 animales). Salidas: img/slr_dia1_explor_todos.png, img/slr_dia1_dist_todos.png
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from scipy.stats import studentized_range
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(os.path.dirname(AQUI), "datos", "slr_por_animal.csv"))
d["explor"] = d[["t_A1_dia1_s", "t_A2_dia1_s", "t_A3_dia1_s"]].sum(axis=1)
d["dist"] = d["distancia_dia1_m_min"]
EDADES, TRATS = ("Juvenil", "Adulto"), ("Control", "Sacarosa", "Stevia")


def estrellas(p):
    return "****" if p < 0.0001 else "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


def analizar(var):
    x = d.dropna(subset=[var])
    m = smf.ols(f"{var} ~ C(edad, Sum) * C(trat, Sum)", data=x).fit()
    a = anova_lm(m, typ=3)
    gl = int(m.df_resid)
    print(f"\n== {var}  (n = {len(x)})")
    for fila, nombre in (("C(edad, Sum):C(trat, Sum)", "Interacción"), ("C(trat, Sum)", "Tratamiento"), ("C(edad, Sum)", "Edad")):
        print(f"  {nombre}: F({int(a.loc[fila, 'df'])}, {gl}) = {a.loc[fila, 'F']:.2f}; p = {a.loc[fila, 'PR(>F)']:.4f}")
    mse = m.mse_resid
    tk = {}
    for e in EDADES:
        g = {t: x[(x.edad == e) & (x.trat == t)][var].values for t in TRATS}
        for i in range(3):
            for j in range(i + 1, 3):
                a1, a2 = g[TRATS[i]], g[TRATS[j]]
                q = abs(a1.mean() - a2.mean()) / np.sqrt(mse / 2 * (1 / len(a1) + 1 / len(a2)))
                p = studentized_range.sf(q, 3, gl)
                tk[(e, i, j)] = p
                print(f"  Tukey {e} {TRATS[i]} vs {TRATS[j]}: p = {p:.4f}")
        for t in TRATS:
            print(f"    {e} {t}: n = {len(g[t])}, media = {g[t].mean():.2f}, SEM = {g[t].std(ddof=1) / np.sqrt(len(g[t])):.2f}")
    return x, tk


plt.rcParams.update({"font.family": "Arial", "font.weight": "bold", "axes.linewidth": 2.2})
COLOR = {"Control": (0, 0, 1), "Sacarosa": (1, 0, 0), "Stevia": (0, 150 / 255, 0)}
for var, ylab, salida in (("explor", "Exploración total el día 1 (s)", "slr_dia1_explor_todos"),
                          ("dist", "Distancia recorrida (m/min)", "slr_dia1_dist_todos")):
    x, tk = analizar(var)
    fig, ax = plt.subplots(figsize=(4.6, 4.0), dpi=200)
    tope_g = 0
    for ie, e in enumerate(EDADES):
        xs = ie * 3.6 + np.arange(3)
        med = [x[(x.edad == e) & (x.trat == t)][var].mean() for t in TRATS]
        sem = [x[(x.edad == e) & (x.trat == t)][var].std(ddof=1) / np.sqrt(((x.edad == e) & (x.trat == t)).sum()) for t in TRATS]
        ax.bar(xs, med, 0.9, color=[COLOR[t] for t in TRATS], edgecolor="black", linewidth=1.2, zorder=2)
        ax.errorbar(xs, med, yerr=[np.zeros(3), sem], fmt="none", ecolor="black", elinewidth=2.2, capsize=6, capthick=2.2, zorder=3)
        tope = max(m + s for m, s in zip(med, sem))
        tope_g = max(tope_g, tope)
        sig = sorted([(i, j, p) for (ee, i, j), p in tk.items() if ee == e and p < 0.05], key=lambda c: c[1] - c[0])
        for k, (i, j, p) in enumerate(sig):
            h = tope * (1.07 + 0.13 * k)
            ax.plot([xs[i], xs[i], xs[j], xs[j]], [h - tope * 0.03, h, h, h - tope * 0.03], color="black", lw=1.8)
            ax.text((xs[i] + xs[j]) / 2, h, estrellas(p), ha="center", va="bottom", fontsize=15, fontweight="bold")
            tope_g = max(tope_g, h * 1.12)
    ax.set_xticks([1, 4.6], EDADES, fontsize=14)
    ax.set_ylabel(ylab, fontsize=13)
    ax.set_ylim(0, tope_g * 1.12)
    ax.tick_params(width=2.2, length=6, labelsize=13)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, "img", salida + ".png"), facecolor="white")
    plt.close(fig)
    # cohorte: la distancia se compara también por año (los controles son todos de 2024-2025)
    if var == "dist":
        print("\n  distancia por año:", x.groupby("anio")[var].agg(["count", "mean"]).round(2).to_dict())
        print("  distancia por año y tratamiento:\n", x.groupby(["anio", "trat"])[var].agg(["count", "mean"]).round(2))
