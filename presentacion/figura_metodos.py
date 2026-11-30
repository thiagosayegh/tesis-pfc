"""Esquema de los tres métodos del análisis multivariado (PCA, clustering jerárquico, Random Forest).
Dibujo propio, sin datos reales: solo ilustra qué hace cada método. Salida: img/metodos_ml.png"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
TINTA, GRIS = "#141414", "#8A8A8A"
AZUL, ROJO, VERDE = "#0000FF", "#FF0000", "#009600"
plt.rcParams["font.family"] = "Arial"

fig, axs = plt.subplots(1, 3, figsize=(12.9, 3.0))
for ax in axs:
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

# 1. PCA: una nube alargada y sus dos ejes
ax = axs[0]
rng = np.random.default_rng(3)
p = rng.normal(size=(70, 2)) * [1.6, 0.45]
ang = np.deg2rad(32)
R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
p = p @ R.T
ax.scatter(p[:, 0], p[:, 1], s=22, color=GRIS, alpha=0.75, linewidths=0)
for largo, nombre, d in ((3.0, "CP1", (0.25, 0.25)), (1.15, "CP2", (-0.15, 0.25))):
    v = R @ (np.array([largo, 0]) if nombre == "CP1" else np.array([0, largo]))
    ax.annotate("", xy=v, xytext=-v * (1 if nombre == "CP1" else 0), arrowprops=dict(arrowstyle="-|>", color=TINTA, lw=2.2))
    ax.text(v[0] + d[0], v[1] + d[1], nombre, fontsize=17, color=TINTA, fontweight="bold")
ax.plot([-3.6, -3.6, 3.9], [3.0, -2.6, -2.6], color=GRIS, lw=1)
ax.text(0.15, -3.05, "Medida 1", fontsize=13, color=GRIS, ha="center")
ax.text(-3.95, 0.2, "Medida 2", fontsize=13, color=GRIS, va="center", rotation=90)
ax.set_xlim(-4.2, 4.2); ax.set_ylim(-3.3, 3.2)

# 2. clustering jerárquico: un dendrograma
ax = axs[1]
x = [0, 1, 2.2, 3.2, 4.6, 5.6]
for xi in x:
    ax.plot(xi, 0, "o", color=GRIS, ms=11)
def une(xa, ya, xb, yb, h):
    ax.plot([xa, xa, xb, xb], [ya, h, h, yb], color=TINTA, lw=2)
    return (xa + xb) / 2
a = une(x[0], 0.12, x[1], 0.12, 0.8)
b = une(x[2], 0.12, x[3], 0.12, 1.1)
c = une(x[4], 0.12, x[5], 0.12, 0.7)
d = une(a, 0.8, b, 1.1, 2.0)
une(d, 2.0, c, 0.7, 3.0)
ax.plot([-0.5, 6.1], [1.55, 1.55], color=GRIS, lw=1.2, ls=(0, (5, 4)))
ax.text(6.15, 1.55, "corte", fontsize=13, color=GRIS, va="center")
ax.text(2.8, -0.75, "Animales", fontsize=13, color=GRIS, ha="center")
ax.set_xlim(-1.2, 7.4); ax.set_ylim(-1.0, 3.4)

# 3. Random Forest: tres árboles que votan
ax = axs[2]
def arbol(x0, color):
    ax.plot([x0, x0 - 0.5, x0 - 0.8], [3, 2.2, 1.4], color=TINTA, lw=1.8)
    ax.plot([x0 - 0.5, x0 - 0.2], [2.2, 1.4], color=TINTA, lw=1.8)
    ax.plot([x0, x0 + 0.5, x0 + 0.2], [3, 2.2, 1.4], color=TINTA, lw=1.8)
    ax.plot([x0 + 0.5, x0 + 0.8], [2.2, 1.4], color=TINTA, lw=1.8)
    for xx, yy in ((x0, 3), (x0 - 0.5, 2.2), (x0 + 0.5, 2.2)):
        ax.plot(xx, yy, "o", color="white", mec=TINTA, mew=1.8, ms=9)
    ax.add_patch(plt.Rectangle((x0 - 0.22, 0.55), 0.44, 0.44, color=color))
for x0, col in ((1.0, ROJO), (3.3, ROJO), (5.6, AZUL)):
    arbol(x0, col)
ax.annotate("", xy=(8.0, 1.9), xytext=(6.7, 1.9), arrowprops=dict(arrowstyle="-|>", color=TINTA, lw=2.2))
ax.add_patch(plt.Rectangle((8.3, 1.5), 0.8, 0.8, color=ROJO))
ax.text(8.7, 0.85, "voto", fontsize=13, color=GRIS, ha="center")
ax.text(3.3, 0.0, "Cada árbol propone un grupo", fontsize=13, color=GRIS, ha="center")
ax.set_xlim(-0.3, 9.6); ax.set_ylim(-0.4, 3.5)

fig.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02, wspace=0.08)
fig.savefig(os.path.join(AQUI, "img", "metodos_ml.png"), dpi=220, facecolor="white")
print("ok")
