"""Figuras para las correcciones de Sol del 28 nov. 2026 (PDF "presentacion 261128").

Uso: python figuras_sol_261130.py "<ruta al esquema SLR de Sol (.webp)>"
- NOR T2, T3 y T4 sin los corchetes entre edades (solo diferencias dentro de cada edad), a partir de los PDF de la tesina.
- Neurogénesis control vs. sacarosa sin la numeración del eje Y (el título del eje queda pegado al eje).
- Fotos de T1 y de T2/T3/T4, recortadas del esquema del NOR, para la tira "T1 → ITI → ensayo".
- Esquema nuevo de la SLR (Sol), con la errata "Configurationes" corregida.
"""
import os
import sys
import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
FIG = os.path.join(AQUI, "..", "figuras")
ZOOM = 4


def recortar(im, pad=12):
    a = np.asarray(im.convert("L"))
    ys, xs = np.where(a < 245)
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))


def png(page, salida):
    pix = page.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    recortar(im).save(salida)


# ----------------------------------------------------------------- NOR: corchetes entre edades
# (x0, x1, y_arriba) de cada corchete que une barras de edades distintas, y el texto de sus asteriscos
SACAR = {
    "T2": [(90.2, 156.5, 58.1, 88.2, 68.3)],
    "T3": [(90.2, 159.4, 58.1, 84.7, 68.6), (108.2, 177.4, 27.7, 36.2, 71.8)],
    "T4": [(104.2, 170.4, 27.7, 70.2, 36.2)],
}
for t, corchetes in SACAR.items():
    doc = pymupdf.open(os.path.join(FIG, "Fig5_NOR_%s_es.pdf" % t))
    p = doc[0]
    for x0, x1, y, yb0, yb1 in corchetes:
        # asteriscos centrados sobre el corchete
        xc = (x0 + x1) / 2
        for b in p.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    tx = "".join(c["c"] for c in s["chars"])
                    bx = s["bbox"]
                    if "✱" in tx and abs((bx[0] + bx[2]) / 2 - xc) < 1.5 and bx[3] <= y + 0.5:
                        p.add_redact_annot(pymupdf.Rect(bx), fill=(1, 1, 1))
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for x0, x1, y, yb0, yb1 in corchetes:
        blanco = dict(color=(1, 1, 1), width=3.4)
        p.draw_line((x0 - 1.7, y), (x1 + 1.7, y), lineCap=2, **blanco)   # barra horizontal
        p.draw_line((x0, y), (x0, yb0 + 0.4), lineCap=0, **blanco)       # patas
        p.draw_line((x1, y), (x1, yb1 + 0.4), lineCap=0, **blanco)
    png(p, os.path.join(IMG, "nor_%s_edad.png" % t.lower()))
    print("nor_%s_edad.png" % t.lower())

# ------------------------------------------------- neurogénesis control vs. sacarosa: sin números en Y
for nombre in ("pcna", "dcx", "pcna_dcx"):
    doc = pymupdf.open(os.path.join(FIG, "Fig5_IHC_%s.pdf" % nombre))
    p = doc[0]
    numeros, titulo_x1 = [], 0
    for b in p.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                tx = "".join(c["c"] for c in s["chars"]).strip()
                if l["dir"] == (1.0, 0.0) and tx.replace(".", "").isdigit() and s["bbox"][0] < 60:
                    numeros.append(pymupdf.Rect(s["bbox"]))
                elif l["dir"] != (1.0, 0.0):
                    titulo_x1 = max(titulo_x1, s["bbox"][2])
    for r in numeros:
        p.add_redact_annot(r, fill=(1, 1, 1))
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    pix = p.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    # se quita la franja vacía entre el título del eje y el eje, para que el título quede pegado
    c0 = int((titulo_x1 + 3) * ZOOM)
    c1 = int((max(r.x1 for r in numeros) + 0.6) * ZOOM)
    a = np.asarray(im)
    im = Image.fromarray(np.concatenate([a[:, :c0], a[:, c1:]], axis=1))
    recortar(im).save(os.path.join(IMG, "ihc_%s_sinY.png" % nombre))
    print("ihc_%s_sinY.png" % nombre)

# ------------------------------------------------------------- fotos del NOR (T1 y ensayos)
proto = Image.open(os.path.join(IMG, "nor_protocolo.png")).convert("RGB")
for t, caja in (("t1", (1168, 136, 1830, 671)), ("t2", (3, 977, 662, 1509)), ("t3", (722, 977, 1384, 1509)), ("t4", (1444, 977, 2103, 1509))):
    proto.crop(caja).save(os.path.join(IMG, "nor_foto_%s.png" % t))
    print("nor_foto_%s.png" % t)

# ------------------------------------------------------------------ esquema SLR de Sol
if len(sys.argv) > 1:
    im = Image.open(sys.argv[1]).convert("RGB")
    a = np.asarray(im.convert("L")).astype(int)
    # zona del rótulo "Configurationes": arriba del recuadro d-SLR
    x0, y0, x1, y1 = int(im.width * 0.315), int(im.height * 0.135), int(im.width * 0.425), int(im.height * 0.175)
    sub = a[y0:y1, x0:x1] < 128
    ys, xs = np.where(sub)
    bx = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max())
    d = ImageDraw.Draw(im)
    d.rectangle((bx[0] - 2, bx[1] - 3, bx[2] + 3, bx[3] + 3), fill="white")
    alto = bx[3] - bx[1]
    f = ImageFont.truetype("ariali.ttf", int(alto * 1.1))
    d.text((bx[0] - 4, bx[1] - int(alto * 0.12)), "Configuraciones", fill=(20, 20, 20), font=f)
    im.save(os.path.join(IMG, "slr_esquema_sol.png"))
    print("slr_esquema_sol.png", bx)
