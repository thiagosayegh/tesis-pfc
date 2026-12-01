"""Segmentación de la capa granular (GCL) + zona subgranular (SGZ) de cada labio del giro dentado."""
import os, sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from ets import leer

PX = 0.65  # µm/px a 20x


def otsu(v):
    h, e = np.histogram(v, 256)
    c = (e[:-1] + e[1:]) / 2
    w0 = np.cumsum(h); w1 = w0[-1] - w0
    m0 = np.cumsum(h * c) / np.maximum(w0, 1)
    m1 = (np.sum(h * c) - np.cumsum(h * c)) / np.maximum(w1, 1)
    return c[np.argmax(w0 * w1 * (m0 - m1) ** 2)]


def campo(a):
    """máscara del campo iluminado (círculo del DSU), con margen"""
    g = ndi.gaussian_filter(a[1].astype(float), 10)
    dark = np.percentile(g, 1)
    m = g > dark + 0.4 * (np.percentile(g, 60) - dark)
    lab, n = ndi.label(m)
    if n > 1:
        m = lab == (np.argmax(ndi.sum(m, lab, range(1, n + 1))) + 1)
    m = ndi.binary_fill_holes(m)
    return ndi.binary_erosion(m, iterations=20)


def fondo(img, campo_m, tam=160):
    """fondo por apertura morfológica (como el rolling ball de Fiji), sobre la imagen reducida 4 veces"""
    g = ndi.gaussian_filter(img.astype(float), 4)
    g = np.where(campo_m, g, np.median(g[campo_m]))
    d = g[::4, ::4]
    b = ndi.grey_opening(d, size=(tam // 4, tam // 4))
    b = ndi.gaussian_filter(b, 6)
    return ndi.zoom(b, 4, order=1)[:img.shape[0], :img.shape[1]]


def capa_granular(a, campo_m):
    """GCL: banda densa de núcleos DAPI (en los controles el canal RFP es muy débil). Devuelve etiquetas (0 = fondo)."""
    c0 = a[0].astype(float)
    bg = fondo(c0, campo_m, 200)
    r = ndi.gaussian_filter(c0, 9) / np.maximum(bg, 1)
    t = otsu(r[campo_m])
    m = (r > t) & campo_m
    m = ndi.binary_opening(m, iterations=5)
    m = ndi.binary_closing(m, iterations=8)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    out = np.zeros_like(lab)
    if n == 0:
        return out, r, t
    areas = ndi.sum(m, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(areas) if s * PX * PX > 12000]  # > 12.000 µm²
    for k, i in enumerate(sorted(keep, key=lambda i: -areas[i - 1])):
        out[lab == i] = k + 1
    return out, r, t


if __name__ == "__main__":
    OUT = os.path.join(os.path.dirname(__file__), "seg")
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[1:]:
        a = leer(n)
        cm = campo(a)
        lab, r, t = capa_granular(a, cm)
        lo, hi = np.percentile(a[1], [5, 99.8])
        g = (np.clip((a[1] - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
        rgb = np.dstack([g, g, g])
        cols = [(255, 60, 60), (60, 255, 60), (60, 120, 255), (255, 255, 0)]
        for k in range(1, lab.max() + 1):
            edge = (lab == k) & ~ndi.binary_erosion(lab == k, iterations=3)
            rgb[edge] = cols[(k - 1) % 4]
        edge = cm & ~ndi.binary_erosion(cm, iterations=3)
        rgb[edge] = (255, 0, 255)
        Image.fromarray(rgb).resize((512, 512)).save(os.path.join(OUT, n + ".jpg"), quality=85)
        print(n, lab.max(), [int((lab == k).sum() * PX * PX) for k in range(1, lab.max() + 1)])
