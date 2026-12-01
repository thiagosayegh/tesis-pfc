"""Conteo de neuronas DCX+ (somas) en el canal DCX.

1. Candidatos: máximos de un detector de manchas del tamaño de un soma (diferencia de gaussianas,
   sigma 4 y 10 px = 2,6 y 6,5 µm), que responde fuerte a cuerpos redondos de ~10 µm y poco a las dendritas.
2. Se cuenta como soma si, además, el promedio de la señal sobre el fondo en un disco de 4 µm de radio
   alrededor del centro supera K_SOMA veces el ruido de esa misma imagen (desvío robusto). Los puntitos
   y los cruces de dendritas son chicos y quedan por debajo.
El criterio es relativo al ruido de cada imagen, así no depende del nivel de fondo, que difiere entre tandas.
"""
import numpy as np
from scipy import ndimage as ndi

K_DOG = 8.0
K_SOMA = 8.0
DIST_MIN_PX = 13       # ~8 µm entre centros de somas vecinos
R_DISCO = 6            # px (4 µm)


def _mad(v):
    return 1.4826 * np.median(np.abs(v - np.median(v)))


def somas_dcx(c2, bg2, cm, px=0.65):
    c = c2.astype(float)
    dog = ndi.gaussian_filter(c, 4) - ndi.gaussian_filter(c, 10)
    yy, xx = np.mgrid[-R_DISCO:R_DISCO + 1, -R_DISCO:R_DISCO + 1]
    disco = ((yy ** 2 + xx ** 2) <= R_DISCO ** 2).astype(float); disco /= disco.sum()
    med = ndi.convolve(c - bg2, disco, mode="nearest")
    pk = (dog == ndi.maximum_filter(dog, size=DIST_MIN_PX)) & (dog >= K_DOG * _mad(dog[cm])) \
        & (med >= K_SOMA * _mad(med[cm])) & cm
    ys, xs = np.nonzero(pk)
    return ys, xs, ndi.binary_dilation(pk, iterations=8)
