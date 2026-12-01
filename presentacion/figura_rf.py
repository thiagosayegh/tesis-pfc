# Random Forest de la SLR: figura para la presentación, en lugar de la matriz de confusión.
#   A: porcentaje de animales de cada grupo que el modelo clasificó bien (la diagonal de la matriz), con el nivel de azar.
#   B: importancia por permutación de cada medida.
# Los números se leen de analisis/resultados_multivariado.txt (salida de analisis/slr_multivariado.py). Salida: img/ml_rf_aciertos.png
import os, re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(os.path.dirname(AQUI), "analisis", "resultados_multivariado.txt"), encoding="utf-8").read().split("\n")
i0 = next(i for i, l in enumerate(t) if l.startswith("matriz de confusión"))
GRUPOS = ["Juvenil control", "Juvenil sacarosa", "Juvenil stevia", "Adulto control", "Adulto sacarosa", "Adulto stevia"]
columnas = re.split(r"\s{2,}", t[i0 + 1].strip())
matriz = {}
for l in t[i0 + 2:i0 + 8]:
    nombre = next(g for g in GRUPOS if l.startswith(g))
    matriz[nombre] = dict(zip(columnas, [float(x) for x in l[len(nombre):].split()]))
aciertos = [100 * matriz[g][g] for g in GRUPOS]
i1 = next(i for i, l in enumerate(t) if l.startswith("importancia por permutación"))
imp = []
for l in t[i1 + 1:i1 + 6]:
    m = re.match(r"(.+?)\s{2,}(-?[\d.]+) ± ([\d.]+)", l)
    imp.append((m.group(1), float(m.group(2)), float(m.group(3))))
imp.sort(key=lambda x: x[1])
print(dict(zip(GRUPOS, aciertos)), imp)

plt.rcParams.update({"font.family": "Arial", "font.weight": "bold", "axes.linewidth": 2.0, "axes.labelweight": "bold"})
COLOR = {"control": (0, 0, 1), "sacarosa": (1, 0, 0), "stevia": (0, 150 / 255, 0)}
fig, (a, b) = plt.subplots(1, 2, figsize=(10.2, 4.6), dpi=220, gridspec_kw={"width_ratios": [1.45, 1]})

x = [0, 1, 2, 3.6, 4.6, 5.6]
a.bar(x, aciertos, 0.86, color=[COLOR[g.split()[1]] for g in GRUPOS], edgecolor="black", linewidth=1.2, zorder=2)
for xi, v in zip(x, aciertos):
    a.text(xi, v + 1.5, "%d%%" % round(v), ha="center", va="bottom", fontsize=14)
a.axhline(100 / 6, color="black", ls=(0, (5, 4)), lw=1.8, zorder=3)
a.text(6.2, 100 / 6 + 1.0, "azar: 17%", ha="left", va="bottom", fontsize=13)
a.set_xticks([1, 4.6], ["Juvenil", "Adulto"], fontsize=15)
a.set_ylabel("Animales bien clasificados (%)", fontsize=14)
a.set_ylim(0, 68)
a.set_xlim(-0.75, 7.75)
a.set_yticks(range(0, 61, 20))
a.tick_params(width=2.0, length=6, labelsize=14)
a.set_title("A", loc="left", fontsize=17, pad=10, fontweight="bold")

y = np.arange(len(imp))
ROT = {"DI (día 2)": "Índice de discriminación", "Exploración (día 2)": "Exploración (día 2)"}
b.barh(y, [v for _, v, _ in imp], 0.7, color=["black" if n.startswith("DI") else "0.62" for n, _, _ in imp], edgecolor="black", linewidth=1.0, zorder=2)
b.errorbar([v for _, v, _ in imp], y, xerr=[np.zeros(len(imp)), [d for _, _, d in imp]], fmt="none", ecolor="black", elinewidth=1.6, capsize=4, capthick=1.6, zorder=3)
b.set_yticks(y, [ROT.get(n, n.replace(" (día 1)", " (día 1)")) for n, _, _ in imp], fontsize=13.5)
b.set_xlabel("Importancia por permutación", fontsize=14)
b.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("%.2f" % v).replace(".", ",") if v else "0"))
b.tick_params(width=2.0, length=6, labelsize=13)
b.set_xlim(0, 0.145)
b.set_title("B", loc="left", fontsize=17, pad=10, fontweight="bold")
for eje in (a, b):
    for lado in ("top", "right"):
        eje.spines[lado].set_visible(False)
fig.tight_layout(w_pad=2.5)
salida = os.path.join(AQUI, "img", "ml_rf_aciertos.png")
fig.savefig(salida, facecolor="white")
print(salida)
