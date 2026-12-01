"""Capa molecular (ML) de cada labio, para la ROI de DCX (GCL + SGZ + ML), como en la figura del protocolo.

1. Línea central del labio: se recorre la capa granular de punta a punta (distancia geodésica dentro de la
   máscara) y se toma el centroide de cada tramo de 20 µm.
2. Cada píxel fuera del labio queda de un lado o del otro de esa línea (signo del producto vectorial con la
   tangente). Los que caen más allá de las puntas no se asignan.
3. Lado del hilus: si hay otro labio en la imagen, el lado que lo mira; si no, el lado con más somas DCX+
   pegados a la capa granular (la SGZ está del lado del hilus) y, si no hay somas, el lado con más núcleos
   neuronales (el hilus tiene neuronas; la ML casi no).
4. ML = franja del lado opuesto, hasta PROF µm desde el borde de la GCL/SGZ.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csgraph, coo_matrix
from scipy.spatial import cKDTree

PX = 0.65


def _geodesica(mask, ds=4):
    """distancia geodésica desde una punta del labio, sobre la máscara reducida ds veces"""
    m = mask[::ds, ::ds]
    ys, xs = np.nonzero(m)
    idx = -np.ones(m.shape, int); idx[ys, xs] = np.arange(len(ys))
    rows, cols, w = [], [], []
    for dy, dx, c in ((0, 1, 1), (1, 0, 1), (1, 1, 1.414), (1, -1, 1.414)):
        y2, x2 = ys + dy, xs + dx
        ok = (y2 >= 0) & (y2 < m.shape[0]) & (x2 >= 0) & (x2 < m.shape[1])
        ok[ok] &= idx[y2[ok], x2[ok]] >= 0
        rows += list(idx[ys[ok], xs[ok]]); cols += list(idx[y2[ok], x2[ok]]); w += [c] * ok.sum()
    g = coo_matrix((w, (rows, cols)), shape=(len(ys), len(ys))).tocsr()
    cy, cx = ys.mean(), xs.mean()
    e0 = np.argmax((ys - cy) ** 2 + (xs - cx) ** 2)
    d0 = csgraph.dijkstra(g, directed=False, indices=e0)
    d0[~np.isfinite(d0)] = 0
    e1 = np.argmax(d0)
    d1 = csgraph.dijkstra(g, directed=False, indices=e1)
    d1[~np.isfinite(d1)] = 0
    return ys * ds, xs * ds, d1 * ds


def linea_central(mask, paso=31):
    ys, xs, g = _geodesica(mask)
    if len(ys) < 20:
        return None
    b = (g // paso).astype(int)
    pts = np.array([[ys[b == i].mean(), xs[b == i].mean()] for i in np.unique(b)])
    if len(pts) < 2:
        return None
    # densificar cada 3 px
    out = [pts[0]]
    for p, q in zip(pts[:-1], pts[1:]):
        n = max(int(np.hypot(*(q - p)) / 3), 1)
        out += [p + (q - p) * t for t in np.linspace(0, 1, n + 1)[1:]]
    return np.array(out)


def lados(shape, linea):
    """+1 / -1 según el lado de la línea central; 0 más allá de las puntas"""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    P = np.c_[yy.ravel(), xx.ravel()].astype(float)
    tree = cKDTree(linea)
    _, j = tree.query(P)
    t = np.gradient(linea, axis=0)[j]
    v = P - linea[j]
    cruz = t[:, 0] * v[:, 1] - t[:, 1] * v[:, 0]
    s = np.sign(cruz)
    # más allá de las puntas: el punto más cercano es un extremo y la proyección sobre la tangente sale afuera
    for e, sg in ((0, -1), (len(linea) - 1, 1)):
        fuera = (j == e) & (np.sign((v * t).sum(1)) == sg)
        s[fuera] = 0
    return s.reshape(shape)


def capa_molecular(a, cm, lab, roi_lab, pos_dcx, ys_n, xs_n, prof_um=100):
    prof = prof_um / PX
    somas = ndi.binary_opening(pos_dcx, iterations=3)       # quedan los somas, no las dendritas
    pts = np.zeros(lab.shape, bool); pts[ys_n, xs_n] = True
    out = np.zeros_like(lab)
    info = {}
    hilus = {}
    for k in range(1, lab.max() + 1):
        mk = lab == k
        lin = linea_central(mk)
        if lin is None:
            continue
        s = lados(lab.shape, lin)
        dk = ndi.distance_transform_edt(roi_lab != k)
        cerca = cm & (dk > 0) & (dk <= 30 / PX) & (roi_lab == 0)
        lejos = cm & (dk > 20 / PX) & (dk <= 120 / PX) & (lab == 0)
        motivo = None
        otros = (lab > 0) & ~mk
        if otros.any():
            v = s[otros & (s != 0)]
            if len(v) and abs(v.mean()) > 0.5:
                hil = np.sign(v.mean()); motivo = "otro labio"
        if motivo is None:
            # somas DCX+ dentro de la ROI o pegados a ella, de cada lado de la línea central
            zona = ((roi_lab == k) | cerca) & somas
            sp, sm = (zona & (s > 0)).sum(), (zona & (s < 0)).sum()
            if max(sp, sm) > 150 and max(sp, sm) > 2 * min(sp, sm):
                hil = 1 if sp > sm else -1; motivo = "somas DCX"
        if motivo is None:
            npos, nneg = (pts & lejos & (s > 0)).sum() / max((lejos & (s > 0)).sum(), 1), (pts & lejos & (s < 0)).sum() / max((lejos & (s < 0)).sum(), 1)
            hil = 1 if npos > nneg else -1; motivo = "neuronas"
        ml = cm & (s == -hil) & (dk > 0) & (dk <= prof) & (lab == 0) & (roi_lab == 0)
        # solo la franja conectada al labio
        l2, _ = ndi.label(ml)
        keep = np.unique(l2[ml & (dk <= 3)]); keep = keep[keep > 0]
        out[np.isin(l2, keep) & (out == 0)] = k
        info[k] = motivo
        hilus[k] = (s, hil)
    return out, info, hilus
