import os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
from ets import leer
from seg import campo, capa_granular, fondo, PX


def nucleos(c1, campo_m):
    """centros de núcleos en C1 (máximos locales de una diferencia de gaussianas) e intensidad de cada uno"""
    c = c1.astype(float)
    dog = ndi.gaussian_filter(c, 3) - ndi.gaussian_filter(c, 9)
    mx = ndi.maximum_filter(dog, size=11)
    pk = (dog == mx) & (dog > np.percentile(dog[campo_m], 90)) & campo_m
    ys, xs = np.nonzero(pk)
    sm = ndi.gaussian_filter(c, 2)
    return ys, xs, sm[ys, xs]


if __name__ == "__main__":
    for n in sys.argv[1:]:
        a = leer(n)
        cm = campo(a)
        lab, r, t = capa_granular(a, cm)
        roi = ndi.binary_dilation(lab > 0, iterations=10)
        bg = fondo(a[1], cm, 200)
        ys, xs, I = nucleos(a[1], cm)
        rel = (I - bg[ys, xs]) / bg[ys, xs]
        inn = roi[ys, xs]
        med = np.median(rel[inn])
        q = rel[inn] / med
        print(n, "nucleos en ROI", inn.sum(), "mediana rel", round(med, 2),
              "percentiles de rel/mediana", np.round(np.percentile(q, [50, 90, 95, 99, 99.5, 100]), 2),
              ">2x", (q > 2).sum(), ">2.5x", (q > 2.5).sum(), ">3x", (q > 3).sum())
