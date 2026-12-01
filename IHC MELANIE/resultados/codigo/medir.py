"""Mide las imágenes a 20x según el "Protocolo de cuantificación en Fiji":
- ROI PCNA (Ki67 en el protocolo) = GCL + SGZ de cada labio; conteo de los núcleos muy brillantes.
- ROI DCX = GCL + SGZ + capa molecular (ML) de cada labio; área positiva (%), media, densidad integrada,
  mín./máx., fondo en una región pequeña sin señal fuera del giro dentado y MFI corregida.
Salida: medidas.csv y superposiciones en sup/"""
import os, sys, csv
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from ets import leer, px_um, animales
from seg import campo, capa_granular, fondo, PX
from nucleos import nucleos
from ml import capa_molecular
from dcxcel import somas_dcx

AQUI = os.path.dirname(__file__)
SUP = os.path.join(AQUI, "sup")
os.makedirs(SUP, exist_ok=True)

DIL_SGZ = 20       # px (13 µm): la GCL se agranda para incluir la zona subgranular
Q_BRILLO = 2.5     # núcleo "muy brillante": intensidad sobre el fondo >= 2,5 veces la mediana de sus vecinos
R_VECINOS = 77     # px = 50 µm
T_DCX = 1.5        # píxel DCX+: señal >= 1,5 veces el fondo local (mismo criterio en todas las imágenes)
PROF_ML = 100      # µm de capa molecular incluidos en la ROI de DCX
LADO_BG = 62       # px = 40 µm: lado del cuadrado de fondo


def cuadrado_fondo(cm, excluir, pos, roi_k, cy, cx):
    """cuadrado de 40 µm sin señal específica (fuera de las ROI y con como máximo 1 % de píxeles DCX+),
    pegado al labio: su borde a menos de 20 µm de la ROI del labio; entre los posibles, el más cercano al
    centro del labio. Si no hay ninguno, se amplía la distancia de a 20 µm."""
    malo = ~cm | excluir
    S = ndi.uniform_filter(malo.astype(float), size=LADO_BG, mode="constant", cval=1.0)
    Sd = ndi.uniform_filter(ndi.binary_dilation(pos, iterations=2).astype(float), size=LADO_BG, mode="constant")
    h = LADO_BG // 2
    dist = ndi.distance_transform_edt(~roi_k)
    yy, xx = np.mgrid[h:cm.shape[0] - h:4, h:cm.shape[1] - h:4]
    libre = (S[yy, xx] < 1e-6) & (Sd[yy, xx] <= 0.01)
    for extra in (31, 62, 93, 124):
        ok = libre & (dist[yy, xx] <= h * 1.42 + extra)
        if ok.any():
            d = (yy[ok] - cy) ** 2 + (xx[ok] - cx) ** 2
            k = np.argmin(d)
            y, x = yy[ok][k], xx[ok][k]
            return (y - h, x - h, y - h + LADO_BG, x - h + LADO_BG)
    return None


def medir(n, guardar=True):
    a = leer(n)
    cm = campo(a)
    lab, _, _ = capa_granular(a, cm)
    # ROI provisoria (GCL + 13 µm) para ubicar la capa molecular y el lado del hilus
    if lab.max():
        d, (iy, ix) = ndi.distance_transform_edt(lab == 0, return_indices=True)
        roi0 = np.where((d <= DIL_SGZ) & cm, lab[iy, ix], 0)
    else:
        roi0 = lab
    # núcleos del canal RFP (PCNA)
    bg1 = fondo(a[1], cm, 200)
    ys, xs, I = nucleos(a[1], cm)
    rel = (I - bg1[ys, xs]) / bg1[ys, xs]
    # DCX
    c2 = a[2].astype(float)
    bg2 = fondo(c2, cm, 60)
    r2 = ndi.gaussian_filter(c2, 1) / np.maximum(bg2, 1)
    pos = ndi.binary_opening((r2 >= T_DCX) & cm, iterations=1)
    _, lado, lados_k = capa_molecular(a, cm, lab, roi0, pos, ys, xs, PROF_ML)
    # ROI definitiva de cada labio: GCL + 5 µm de borde + SGZ = franja de 25 µm del lado del hilus;
    # ML = franja de PROF_ML µm del lado opuesto (sin hilus identificado: GCL + 13 µm y sin ML)
    roi_lab = np.zeros_like(lab); ml = np.zeros_like(lab)
    for k in range(1, lab.max() + 1):
        dk = ndi.distance_transform_edt(lab != k)
        if k in lados_k:
            sk, hil = lados_k[k]
            rk = cm & ((dk <= 8) | ((dk <= 38) & (sk == hil)))
            mk = cm & (sk == -hil) & (dk > 8) & (dk <= 8 + PROF_ML / PX) & (lab == 0)
        else:
            rk = cm & (dk <= DIL_SGZ); mk = np.zeros_like(cm)
        roi_lab[rk & (roi_lab == 0)] = k
        ml[mk & (ml == 0)] = k
    ml[roi_lab > 0] = 0
    ysd, xsd, msoma = somas_dcx(c2, bg2, cm)
    msoma_d = ndi.binary_dilation(msoma, iterations=3)
    roi_dcx = np.where(roi_lab > 0, roi_lab, ml)
    # fondo (protocolo): región pequeña sin señal específica al lado de cada labio; se elige dentro del loop
    excl = ndi.binary_dilation((roi_dcx > 0) | (lab > 0), iterations=5)
    cuadrados = {}
    # fondo a la misma distancia del centro del campo que la ROI: el campo circular está más iluminado en el
    # centro (~35 % más que en el borde), así que el fondo se toma del tejido sin señal (fuera del giro dentado
    # y sin DCX+) en anillos de 13 µm alrededor del centro, y a cada píxel de la ROI le toca el fondo de su anillo
    cyf, cxf = ndi.center_of_mass(cm)
    yy, xx = np.mgrid[0:cm.shape[0], 0:cm.shape[1]]
    radio = np.hypot(yy - cyf, xx - cxf)
    zona_bg = cm & ~ndi.binary_dilation((roi_dcx > 0) | (lab > 0), iterations=8) & ~ndi.binary_dilation(pos, iterations=3)
    b = (radio // 20).astype(int)
    nb = b.max() + 1
    cnt = np.bincount(b[zona_bg], minlength=nb); sm = np.bincount(b[zona_bg], weights=c2[zona_bg], minlength=nb)
    ok = cnt >= 200
    perfil = np.interp(np.arange(nb), np.nonzero(ok)[0], sm[ok] / cnt[ok]) if ok.sum() >= 2 else np.full(nb, np.nan)
    fondo_px = perfil[b]

    filas = []
    for k in range(1, roi_lab.max() + 1):
        m = roi_lab == k
        area = m.sum() * PX * PX
        inn = m[ys, xs]
        # cada núcleo se compara con la mediana de los núcleos del mismo labio a menos de 50 µm (sin él mismo),
        # así la viñeta del campo no genera falsos positivos en el borde
        br = np.zeros_like(inn)
        idx = np.nonzero(inn)[0]
        if len(idx) > 5:
            tree = cKDTree(np.c_[ys[idx], xs[idx]])
            for j, vec in zip(idx, tree.query_ball_point(np.c_[ys[idx], xs[idx]], R_VECINOS)):
                v = rel[idx[[q for q in vec if idx[q] != j]]]
                if len(v) >= 5 and rel[j] >= Q_BRILLO * np.median(v):
                    br[j] = True
        sd = m[ysd, xsd]
        dobles = br & msoma_d[ys, xs]
        # inferior / superior: el labio de la izquierda es el inferior (Sol). Con la ML: si la ML queda a la
        # izquierda del labio, el hilus está a su derecha, así que es el labio izquierdo
        cy_k, cx_k = ndi.center_of_mass(m)
        if (ml == k).any():
            my, mx = ndi.center_of_mass(ml == k)
            dx, dy = mx - cx_k, my - cy_k
            nombre = ("inferior" if dx < 0 else "superior") if abs(dx) >= 0.5 * abs(dy) else "a confirmar"
        else:
            nombre = "a confirmar"
        md = roi_dcx == k
        sq = cuadrado_fondo(cm, excl, pos, md, cy_k, cx_k)
        cuadrados[k] = sq
        fondo_cuad = c2[sq[0]:sq[2], sq[1]:sq[3]].mean() if sq else np.nan
        area_d = md.sum() * PX * PX
        media = c2[md].mean()
        filas.append(dict(imagen=n, labio=k, area_um2=area, nucleos_rfp=int(inn.sum()),
                          rfp_brillantes=int(br.sum()), rfp_brillantes_mm2=br.sum() / area * 1e6,
                          dcx_celulas=int(sd.sum()), dcx_celulas_mm2=sd.sum() / area * 1e6,
                          dobles=int(dobles.sum()), dobles_mm2=dobles.sum() / area * 1e6, labio_nombre=nombre,
                          area_dcx_um2=area_d, ml_um2=(ml == k).sum() * PX * PX, lado_hilus=lado.get(k, "sin ML"),
                          dcx_area_pct=100 * pos[md].mean(), dcx_area_pct_gcl=100 * pos[m].mean(),
                          dcx_media=media, dcx_intden=media * area_d, dcx_min=c2[md].min(), dcx_max=c2[md].max(),
                          fondo=fondo_cuad, dcx_mfi_corr=media - fondo_cuad,
                          fondo_radio=fondo_px[md].mean(), mfi_radio=media - fondo_px[md].mean(),
                          toca_borde=bool((m & ~ndi.binary_erosion(cm, iterations=3)).any()),
                          _br=(ys[br], xs[br]), _sd=(ysd[sd], xsd[sd])))
    if os.environ.get("MASCARAS"):
        # máscaras para medir en Fiji: ROI de cada labio (PCNA = GCL/SGZ; DCX = GCL/SGZ + ML), píxeles DCX+ y fondo
        md_dir = os.environ["MASCARAS"]; os.makedirs(md_dir, exist_ok=True)
        Image.fromarray((pos * 255).astype(np.uint8)).save(os.path.join(md_dir, n + "_dcxpos.tif"))
        with open(os.path.join(md_dir, "cuadrados.csv"), "a", encoding="utf-8") as fh:
            for fi in filas:
                k = fi["labio"]
                Image.fromarray(((roi_lab == k) * 255).astype(np.uint8)).save(os.path.join(md_dir, "%s_L%d_gcl.tif" % (n, k)))
                Image.fromarray((((roi_lab == k) | (ml == k)) * 255).astype(np.uint8)).save(os.path.join(md_dir, "%s_L%d_dcx.tif" % (n, k)))
                sq = cuadrados.get(k)
                if sq:
                    fh.write("%s,%d,%d,%d,%d,%d" % (n, k, sq[1], sq[0], sq[3] - sq[1], sq[2] - sq[0]) + chr(10))
    if guardar:
        superponer(n, a, roi_lab, ml, pos, cuadrados, filas)
    return filas, a, cm, lab


def esc(c, p=(3, 99.8)):
    lo, hi = np.percentile(c, p)
    return (np.clip((c.astype(float) - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)


def borde(m, it=3):
    return m & ~ndi.binary_erosion(m, iterations=it)


def superponer(n, a, roi_lab, ml, pos, cuadrados, filas):
    f = ImageFont.truetype("arial.ttf", 30)
    # izquierda: compuesto (azul DAPI, verde PCNA, rojo DCX) con la ROI de PCNA (GCL/SGZ) y los núcleos contados
    izq = np.dstack([esc(a[2]), esc(a[1]), esc(a[0])])
    # derecha: DCX en gris, píxeles DCX+ en amarillo, ROI de DCX (GCL/SGZ en blanco + ML en celeste) y el cuadrado de fondo
    g = esc(a[2])
    der = np.dstack([g, g, g]).astype(float)
    der[pos] = der[pos] * 0.3 + np.array([255, 230, 0]) * 0.7
    der = der.astype(np.uint8)
    for fi in filas:
        k = fi["labio"]
        e = borde(roi_lab == k)
        izq[e] = (255, 255, 255); der[e] = (255, 255, 255)
        der[borde(ml == k)] = (0, 200, 255)
    izq = Image.fromarray(izq); der = Image.fromarray(der)
    d, d2 = ImageDraw.Draw(izq), ImageDraw.Draw(der)
    for fi in filas:
        cy, cx = ndi.center_of_mass(roi_lab == fi["labio"])
        for D in (d, d2):
            D.text((cx - 20, cy - 20), "L%d %s" % (fi["labio"], fi["labio_nombre"][:3]), fill=(255, 255, 255), font=f, stroke_width=3, stroke_fill=(0, 0, 0))
        for y, x in zip(*fi["_br"]):
            d.ellipse((x - 12, y - 12, x + 12, y + 12), outline=(255, 0, 255), width=3)
        for y, x in zip(*fi["_sd"]):
            d2.ellipse((x - 10, y - 10, x + 10, y + 10), outline=(255, 120, 0), width=3)
    for k, sq in cuadrados.items():
        if sq:
            d2.rectangle((sq[1], sq[0], sq[3], sq[2]), outline=(0, 255, 0), width=4)
            d2.text((sq[1], sq[0] - 32), "fondo L%d" % k, fill=(0, 255, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    c = Image.new("RGB", (2048, 1074), "white")
    c.paste(izq, (0, 50)); c.paste(der, (1024, 50))
    dd = ImageDraw.Draw(c)
    dd.text((10, 8), "%s   " % n + "   ".join("L%d (%s): PCNA %d, DCX %d cél., %.1f%%" % (fi["labio"], fi["labio_nombre"], fi["rfp_brillantes"], fi["dcx_celulas"], fi["dcx_area_pct"]) for fi in filas)
            + "   izq.: GCL/SGZ y PCNA+ (violeta)  der.: ML (celeste), DCX+ (amarillo), neuronas DCX+ (naranja)",
            fill="black", font=ImageFont.truetype("arial.ttf", 22))
    c.save(os.path.join(SUP, n + ".jpg"), quality=85)


def nitidez(a, lab):
    """enfoque: energía de alta frecuencia de los núcleos RFP dentro de la GCL, relativa a la intensidad"""
    c = a[1].astype(float)
    m = lab > 0
    if m.sum() < 1000:
        return 0.0
    hf = np.abs(ndi.gaussian_laplace(c, 1.5))
    return float(hf[m].mean() / c[m].mean() * 100)


if __name__ == "__main__":
    PXS = px_um()
    cols = ["animal", "imagen", "labio", "area_um2", "nucleos_rfp", "rfp_brillantes", "rfp_brillantes_mm2",
            "dcx_celulas", "dcx_celulas_mm2", "dobles", "dobles_mm2", "labio_nombre", "area_dcx_um2", "ml_um2", "lado_hilus", "dcx_area_pct", "dcx_area_pct_gcl", "dcx_media", "dcx_intden",
            "dcx_min", "dcx_max", "fondo", "dcx_mfi_corr", "fondo_radio", "mfi_radio", "toca_borde", "nitidez", "n_labios"]
    args = sys.argv[1:]
    if args and args[0] == "elegidas":
        from excel import ELEGIDAS
        solo = [x for v in ELEGIDAS.values() for x in v]
    else:
        solo = args
    w = csv.DictWriter(open(os.path.join(AQUI, "medidas.csv" if not args else "medidas_prueba.csv"), "w", newline="", encoding="utf-8"), fieldnames=cols)
    w.writeheader()
    for an, ns in animales().items():
        for n in ns:
            if PXS[n] != 0.65 or (solo and n not in solo):
                continue
            filas, a, cm, lab = medir(n)
            nt = nitidez(a, lab)
            for fi in filas:
                fi = {k: v for k, v in fi.items() if not k.startswith("_")}
                fi.update(animal=an, nitidez=round(nt, 3), n_labios=len(filas))
                w.writerow(fi)
            if not filas:
                w.writerow(dict(animal=an, imagen=n, labio=0, nitidez=round(nt, 3), n_labios=0))
            print(an, n, len(filas), flush=True)
