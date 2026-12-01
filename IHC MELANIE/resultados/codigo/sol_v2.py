"""Pedido de Sol (19 nov. 2026): medir todo "solo en la parte granular, la que está por arriba de la subgranular,
así medimos la misma cosa; la capa compacta, azul, justo por arriba de las mediciones del DCX".
ROI capa granular = la GCL (banda de DAPI) de cada labio sin la franja de 30 µm del lado del hilus (zona
subgranular). Los 30 µm salen de la foto con las ROI que dibujó Sol: la franja del lado del hilus ocupa ~40 % del
ancho de la banda, unos 30 µm con el campo de 667 µm.
En esa ROI: núcleos PCNA+ muy brillantes (mismo criterio: >= 2,5 veces la mediana de los núcleos vecinos de la
GCL, radio de 50 µm) y somas DCX+ (mismo detector). La máscara se guarda como *_gclsola.tif para medir el DCX en
Fiji (Area Fraction, Mean)."""
import os, sys, json, csv
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from explorar_sgz import preparar, prof_desde_hilus, ELEGIDAS, CA3
from seg import fondo
import medir as M

RES = r"C:/Users/Thiago/tesis-pfc/IHC MELANIE/resultados"
MASC = os.path.join(RES, "fiji", "mascaras")
SGZ_UM = 30
R_DISCO = 6  # px = 4 µm


def disco(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    d = ((yy ** 2 + xx ** 2) <= r * r).astype(float)
    return d / d.sum()


if __name__ == "__main__":
    out = []
    for an, ims in ELEGIDAS.items():
        for n in ims:
            a, cm, lab, lados_k, ys, xs, rel, ysd, xsd = preparar(n)
            for k in range(1, lab.max() + 1):
                if (n, str(k)) in CA3:
                    continue
                roi = np.array(Image.open(os.path.join(MASC, "%s_L%d_gcl.tif" % (n, k)))) > 0
                if k in lados_k:
                    p, _ = prof_desde_hilus(cm, lab, lados_k, k)
                    sola = (lab == k) & (p > SGZ_UM / M.PX)
                else:
                    sola = ndi.binary_erosion(lab == k, iterations=int(SGZ_UM / M.PX))
                Image.fromarray((sola * 255).astype(np.uint8)).save(os.path.join(MASC, "%s_L%d_gclsola.tif" % (n, k)))
                # PCNA+ muy brillantes dentro de la capa granular (referencia: núcleos de la GCL a menos de 50 µm)
                gi = np.nonzero((lab == k)[ys, xs])[0]
                tree = cKDTree(np.c_[ys[gi], xs[gi]]) if len(gi) else None
                n_pcna = 0
                for j in np.nonzero(sola[ys, xs])[0]:
                    vec = [q for q in tree.query_ball_point([ys[j], xs[j]], M.R_VECINOS) if gi[q] != j] if tree is not None else []
                    if len(vec) >= 5 and rel[j] >= M.Q_BRILLO * np.median(rel[gi[vec]]):
                        n_pcna += 1
                n_dcx = int(sum(sola[y, x] for y, x in zip(ysd, xsd)))
                n_dcx_roi = int(sum(roi[y, x] for y, x in zip(ysd, xsd)))
                out.append(dict(imagen=n, labio=k, area_gclsola_um2=sola.sum() * M.PX * M.PX,
                                pcna_gclsola=n_pcna, dcx_gclsola=n_dcx, dcx_roi_anterior=n_dcx_roi))
            print(an, n, flush=True)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sol_v2.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
