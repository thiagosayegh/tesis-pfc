# Análisis multivariado de la SLR, en versión ilustrativa para la defensa (pedido de Thiago, 3 dic. 2026):
#   img/ml_receta.png   qué es cada eje del PCA: las cinco medidas y a qué eje van (cargas reales)
#   img/ml_mapa.png     dónde queda cada grupo: medias ± SEM de los seis grupos en los dos ejes, con los ejes en palabras
#   img/ml_clusters.png qué hay en cada cluster de Ward (k = 2): proporción de cada tratamiento
# Los números se leen de analisis/resultados_multivariado.txt (salida de analisis/slr_multivariado.py).
import os, re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.path import Path
from matplotlib.patches import PathPatch

AQUI = os.path.dirname(os.path.abspath(__file__))
L = open(os.path.join(os.path.dirname(AQUI), "analisis", "resultados_multivariado.txt"), encoding="utf-8").read().split("\n")
GRUPOS = ["Juvenil control", "Juvenil sacarosa", "Juvenil stevia", "Adulto control", "Adulto sacarosa", "Adulto stevia"]


def fila(nombre, desde):
    i = next(k for k in range(desde, len(L)) if L[k].startswith(nombre))
    return [float(x) for x in L[i][len(nombre):].split()]


i_var = next(k for k, l in enumerate(L) if l.startswith("varianza explicada"))
var = [float(x) for x in re.findall(r"[\d.]+", L[i_var].split("acumulada")[0])][:2]
MEDIDAS = ["A1 (día 1)", "A2 (día 1)", "A3 (día 1)", "Exploración (día 2)", "DI (día 2)"]
cargas = {m: fila(m, i_var) for m in MEDIDAS}
i_med = next(k for k, l in enumerate(L) if l.strip().startswith("mean") and "sem" in l)
medias = {g: fila(g, i_med) for g in GRUPOS}              # PC1 media, sem, PC2 media, sem
i_cl = next(k for k, l in enumerate(L) if l.startswith("k con mayor silueta"))
cluster = {g: fila(g, i_cl) for g in GRUPOS}             # animales en el cluster 1 y en el 2
print(var, cargas, medias, cluster, sep="\n")

plt.rcParams.update({"font.family": "Arial"})
COLOR = {"control": (0, 0, 1), "sacarosa": (1, 0, 0), "stevia": (0, 150 / 255, 0)}
GRIS, FONDO = (0.35, 0.35, 0.35), (0.93, 0.93, 0.93)

# --- A: receta de los ejes
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=220)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ROT = {"A1 (día 1)": "Objeto A1, día 1", "A2 (día 1)": "Objeto A2, día 1", "A3 (día 1)": "Objeto A3, día 1",
       "Exploración (día 2)": "Exploración, día 2", "DI (día 2)": "Índice de discriminación"}
ys = [5.3, 4.3, 3.3, 2.3, 0.8]
ejes = {0: (4.0, "Eje 1: cuánto explora", "%d%% de la variación" % round(var[0])),
        1: (0.8, "Eje 2: cuánto discrimina", "%d%% de la variación" % round(var[1]))}
for m, y in zip(MEDIDAS, ys):
    ax.add_patch(FancyBboxPatch((0.05, y - 0.33), 3.95, 0.66, boxstyle="round,pad=0,rounding_size=0.12", fc=FONDO, ec="none"))
    ax.text(0.2, y, ROT[m], va="center", fontsize=13.5)
    k = int(np.argmax(np.abs(cargas[m])))               # eje en el que más pesa
    ye = ejes[k][0]
    v = Path([(4.0, y), (4.85, y), (4.85, ye), (5.7, ye)], [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
    ax.add_patch(PathPatch(v, fc="none", ec=GRIS, lw=1.2 + 4 * abs(cargas[m][k])))
for k, (ye, t1, t2) in ejes.items():
    ax.add_patch(FancyBboxPatch((5.7, ye - 0.6), 4.27, 1.2, boxstyle="round,pad=0,rounding_size=0.15", fc=FONDO, ec="none"))
    ax.text(5.87, ye + 0.2, t1, va="center", fontsize=15, fontweight="bold")
    ax.text(5.87, ye - 0.28, t2, va="center", fontsize=13.5, color=GRIS)
fig.tight_layout(pad=0.2)
fig.savefig(os.path.join(AQUI, "img", "ml_receta.png"), facecolor="white")
plt.close(fig)

# --- B: mapa de los seis grupos
fig, ax = plt.subplots(figsize=(5.6, 4.2), dpi=220)
xs = [medias[g][0] for g in GRUPOS]; yv = [medias[g][2] for g in GRUPOS]
x0, x1, y0, y1 = -1.6, 1.8, -1.0, 0.85
ax.add_patch(Rectangle((x0, 0), x1 - x0, y1, fc=(0.88, 0.95, 0.88), ec="none", zorder=0))
ax.add_patch(Rectangle((x0, y0), x1 - x0, -y0, fc=(0.98, 0.88, 0.88), ec="none", zorder=0))
ax.axhline(0, color=GRIS, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(x1 - 0.05, y1 - 0.07, "discriminan", ha="right", va="top", fontsize=13, color=(0, 0.45, 0))
ax.text(x0 + 0.08, y0 + 0.07, "discriminan menos", ha="left", va="bottom", fontsize=13, color=(0.7, 0, 0))
# rótulos fuera de las barras de error: debajo, arriba o a la derecha de cada símbolo
ROTULO = {"Juvenil control": lambda m1, m2, s1, s2: (m1, m2 - s2 - 0.04, "center", "top"),
          "Adulto control": lambda m1, m2, s1, s2: (m1, m2 + s2 + 0.04, "center", "bottom"),
          "Juvenil stevia": lambda m1, m2, s1, s2: (m1 + s1 + 0.05, m2, "left", "center"),
          "Adulto stevia": lambda m1, m2, s1, s2: (m1, m2 + s2 + 0.04, "center", "bottom"),
          "Adulto sacarosa": lambda m1, m2, s1, s2: (m1 + s1 + 0.05, m2, "left", "center"),
          "Juvenil sacarosa": lambda m1, m2, s1, s2: (m1, m2 - s2 - 0.04, "center", "top")}
for g in GRUPOS:
    edad, tr = g.split()
    m1, s1, m2, s2 = medias[g]
    ax.errorbar(m1, m2, xerr=s1, yerr=s2, fmt="none", ecolor=(0.2, 0.2, 0.2), elinewidth=1, capsize=3, zorder=2)
    ax.scatter(m1, m2, s=190, marker="o" if edad == "Juvenil" else "^", color=COLOR[tr], edgecolor="black", lw=1, zorder=3)
    lx, ly, ha, va = ROTULO[g](m1, m2, s1, s2)
    ax.text(lx, ly, "%s %s" % (tr, "juv." if edad == "Juvenil" else "ad."), ha=ha, va=va, fontsize=13.5, fontweight="bold",
            color=COLOR[tr], zorder=4)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
ax.set_xticks([]); ax.set_yticks([])
for lado in ("top", "right"):
    ax.spines[lado].set_visible(False)
ax.spines["left"].set_linewidth(1.6); ax.spines["bottom"].set_linewidth(1.6)
ax.set_xlabel("Eje 1: explora más  →", fontsize=14, fontweight="bold", loc="right")
ax.set_ylabel("Eje 2: discrimina mejor  →", fontsize=14, fontweight="bold", loc="top")
ax.scatter([], [], s=150, marker="o", color="white", edgecolor="black", label="juvenil")
ax.scatter([], [], s=150, marker="^", color="white", edgecolor="black", label="adulto")
ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.1), frameon=False, fontsize=16, handletextpad=0.3, labelspacing=0.3)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(AQUI, "img", "ml_mapa.png"), facecolor="white")
plt.close(fig)

# --- D: composición de los clusters
fig, ax = plt.subplots(figsize=(6.2, 3.0), dpi=220)
for c in (0, 1):
    n = {tr: sum(cluster[g][c] for g in GRUPOS if g.endswith(tr)) for tr in COLOR}
    tot = sum(n.values())
    izq = 0
    y = 1 - c
    for tr in COLOR:
        w = n[tr] / tot * 100
        ax.barh(y, w, left=izq, height=0.62, color=COLOR[tr], edgecolor="white", lw=1.5)
        if w > 6:
            ax.text(izq + w / 2, y, "%d" % n[tr], ha="center", va="center", fontsize=13, fontweight="bold", color="white")
        izq += w
    ax.text(-2, y, "Cluster %d\n(%d animales)" % (c + 1, tot), ha="right", va="center", fontsize=13)
ax.set_xlim(0, 100); ax.set_ylim(-0.5, 1.5)
ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], fontsize=11)
ax.set_yticks([])
for lado in ("top", "right", "left"):
    ax.spines[lado].set_visible(False)
ax.set_xlabel("Animales de cada tratamiento dentro del cluster", fontsize=12)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(AQUI, "img", "ml_clusters.png"), facecolor="white")
plt.close(fig)
print("ok")
