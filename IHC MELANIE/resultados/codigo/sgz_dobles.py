"""Pedido de Sol (30 nov. 2026):
1) células doble positivas: cuáles de las DCX+ son también Ki67+ (canal RFP, "PCNA" en el código);
2) recuento solo en la zona subgranular (SGZ), sin la capa granular de arriba.

Zonas de cada labio (las mismas máscaras que las versiones anteriores):
- ROI del recuento que analizó Sol (versión "capa granular + subgranular"): GCL + 5 µm de borde + 25 µm hacia
  el hilus (medir.py). Acá se recalcula y se controla que dé los mismos números que esa versión.
- Capa granular sola (versión final, sol_v2.py): la GCL sin su franja de 30 µm del lado del hilus.
- SGZ = ROI del recuento menos la capa granular sola, sin el borde de 5 µm del lado de la capa molecular:
  la franja de 30 µm de la GCL que da al hilus más los 25 µm de hilus pegados a ella.
Criterios sin cambios: Ki67+ = núcleo >= 2,5 veces la mediana de los núcleos vecinos de la ROI (50 µm);
DCX+ = soma detectado en el canal DCX; doble = núcleo Ki67+ sobre un soma DCX+ (a menos de ~7 µm del centro),
igual que la columna "dobles" de medir.py. Salida: sgz_dobles.csv (una fila por imagen y labio)."""
import os, sys, csv
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from explorar_sgz import preparar, prof_desde_hilus, ELEGIDAS, CA3
from dcxcel import somas_dcx
from seg import fondo
import medir as M

RES = r"C:/Users/Thiago/tesis-pfc/IHC MELANIE/resultados"
MASC = os.path.join(RES, "fiji", "mascaras")
AREA = M.PX * M.PX


def masc(n, k, tipo):
    return np.array(Image.open(os.path.join(MASC, "%s_L%d_%s.tif" % (n, k, tipo)))) > 0


if __name__ == "__main__":
    out = []
    for an, ims in ELEGIDAS.items():
        for n in ims:
            a, cm, lab, lados_k, ys, xs, rel, ysd, xsd = preparar(n)
            c2 = a[2].astype(float)
            _, _, msoma = somas_dcx(c2, fondo(c2, cm, 60), cm)
            msoma_d = ndi.binary_dilation(msoma, iterations=3)
            for k in range(1, lab.max() + 1):
                if (n, str(k)) in CA3:
                    continue
                roi = masc(n, k, "gcl")          # ROI del recuento de la versión que analizó Sol
                sola = masc(n, k, "gclsola")     # capa granular sola (versión final)
                if k in lados_k:
                    sk, hil = lados_k[k]
                    sgz = roi & ~sola & ((lab == k) | (sk == hil))
                else:
                    sgz = roi & ~sola
                # Ki67+ con el mismo criterio que medir.py (referencia: núcleos de la ROI a menos de 50 µm)
                inn = roi[ys, xs]; idx = np.nonzero(inn)[0]
                br = np.zeros(len(ys), bool)
                if len(idx) > 5:
                    tree = cKDTree(np.c_[ys[idx], xs[idx]])
                    for j, vec in zip(idx, tree.query_ball_point(np.c_[ys[idx], xs[idx]], M.R_VECINOS)):
                        v = rel[idx[[q for q in vec if idx[q] != j]]]
                        if len(v) >= 5 and rel[j] >= M.Q_BRILLO * np.median(v):
                            br[j] = True
                dob = br & msoma_d[ys, xs]
                fila = dict(animal=an, imagen=n, labio=k)
                for nom, m in (("roi", roi), ("sgz", sgz)):
                    fila.update({"area_%s_um2" % nom: m.sum() * AREA,
                                 "ki67_%s" % nom: int((br & m[ys, xs]).sum()),
                                 "dcx_%s" % nom: int(m[ysd, xsd].sum()),
                                 "dobles_%s" % nom: int((dob & m[ys, xs]).sum())})
                out.append(fila)
            print(an, n, flush=True)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sgz_dobles.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("listo:", len(out), "labios")
