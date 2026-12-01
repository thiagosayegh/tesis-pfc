"""Exploración para el pedido de Sol (19 nov. 2026):
1) dónde caen los somas DCX+ respecto del borde de la capa granular que da al hilus (para separar la SGZ de la GCL);
2) cuánto PCNA tiene el núcleo de cada soma DCX+ (para las células dobles DCX+/PCNA+)."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ets import leer
from seg import campo, capa_granular, fondo
from nucleos import nucleos
from ml import capa_molecular
from dcxcel import somas_dcx
import medir as M

AQUI = os.path.dirname(os.path.abspath(__file__))
ELEGIDAS = json.load(open(os.path.join(AQUI, "elegidas2.json")))
CA3 = {tuple(x) for x in json.load(open(os.path.join(AQUI, "seleccion2.json")))["CA3"]}


def preparar(n):
    a = leer(n); cm = campo(a); lab, _, _ = capa_granular(a, cm)
    d, (iy, ix) = ndi.distance_transform_edt(lab == 0, return_indices=True)
    roi0 = np.where((d <= M.DIL_SGZ) & cm, lab[iy, ix], 0)
    bg1 = fondo(a[1], cm, 200); ys, xs, I = nucleos(a[1], cm); rel = (I - bg1[ys, xs]) / bg1[ys, xs]
    c2 = a[2].astype(float); bg2 = fondo(c2, cm, 60)
    pos = ndi.binary_opening((ndi.gaussian_filter(c2, 1) / np.maximum(bg2, 1) >= M.T_DCX) & cm, iterations=1)
    _, lado, lados_k = capa_molecular(a, cm, lab, roi0, pos, ys, xs, M.PROF_ML)
    ysd, xsd, _ = somas_dcx(c2, bg2, cm)
    return a, cm, lab, lados_k, ys, xs, rel, ysd, xsd


def prof_desde_hilus(cm, lab, lados_k, k):
    """profundidad (px) de cada píxel de la GCL medida desde su borde del lado del hilus; negativo fuera de la GCL"""
    banda = lab == k
    sk, hil = lados_k[k]
    hilus = cm & (sk == hil) & ~banda
    dentro = ndi.distance_transform_edt(~hilus)        # distancia al hilus (para píxeles de la banda)
    fuera = ndi.distance_transform_edt(~banda)          # distancia a la banda (para píxeles fuera)
    return np.where(banda, dentro, -fuera), hilus


if __name__ == "__main__":
    rows = []; somas = []
    for an, ims in ELEGIDAS.items():
        for n in ims:
            a, cm, lab, lados_k, ys, xs, rel, ysd, xsd = preparar(n)
            for k in range(1, lab.max() + 1):
                if (n, str(k)) in CA3 or k not in lados_k:
                    continue
                p, hil = prof_desde_hilus(cm, lab, lados_k, k)
                banda = lab == k
                # núcleos PCNA de la GCL de ese labio (referencia: los granos)
                ing = banda[ys, xs]
                med = np.median(rel[ing]) if ing.sum() else np.nan
                tree = cKDTree(np.c_[ys, xs])
                for y, x in zip(ysd, xsd):
                    pr = p[y, x]
                    if pr < -40 or not (banda[y, x] or (hil[y, x] and pr >= -40)):
                        continue
                    dd, j = tree.query([y, x])
                    somas.append(dict(animal=an, imagen=n, labio=k, prof_um=pr * 0.65,
                                      pcna_q=rel[j] / med if dd <= 6 else np.nan))
    s = pd.DataFrame(somas); s.to_csv(os.path.join(AQUI, "somas_dcx_profundidad.csv"), index=False)
    print("somas DCX analizados:", len(s))
    print("profundidad desde el borde del hilus (µm; negativo = en el hilus, positivo = dentro de la GCL):")
    print(s.prof_um.describe(percentiles=[.1, .25, .5, .75, .8, .9, .95]).round(1))
    print("PCNA del núcleo de cada soma DCX+ / mediana de los granos:")
    print(s.pcna_q.describe(percentiles=[.5, .75, .9, .95, .99]).round(2))
    print(np.histogram(s.pcna_q.dropna().clip(0, 4), bins=16, range=(0, 4))[0])
