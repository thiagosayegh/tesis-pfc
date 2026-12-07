# Versiones más legibles de dos figuras de la defensa (4 dic. 2026, revisión de Thiago):
#   img/ihc_fotos_grande.png   la grilla de inmunofluorescencia sin los rótulos (van como texto en la diapositiva, así la foto ocupa todo el alto)
#   img/slr_esquema_grande.png el esquema de la SLR de Sol, sin el margen vacío y con los rótulos rehechos en letra más grande
import os
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
F = "C:/Windows/Fonts/"
B = lambda n: ImageFont.truetype(F + "arialbd.ttf", n)
R = lambda n: ImageFont.truetype(F + "arial.ttf", n)
I = lambda n: ImageFont.truetype(F + "ariali.ttf", n)

# --- fotos de IHC: solo los paneles
Image.open(os.path.join(IMG, "ihc_fotos.png")).crop((70, 70, 1144, 628)).save(os.path.join(IMG, "ihc_fotos_grande.png"))

# --- esquema de la SLR
im = Image.open(os.path.join(IMG, "slr_esquema_sol.png")).convert("RGB").crop((0, 0, 1711, 715))
d = ImageDraw.Draw(im)
BL = (255, 255, 255)
NG = (0, 0, 0)
# borrar los rótulos chicos
for caja in ((40, 110, 520, 175),        # Arena abierta con claves distales
             (530, 125, 733, 170),       # Configuraciones
             (760, 50, 920, 100),        # (10 min)
             (1190, 50, 1330, 100),      # (5 min)
             (1370, 15, 1711, 75),       # Demanda Cognitiva
             (1455, 175, 1482, 210), (1509, 175, 1545, 210),     # BAJA
             (1455, 500, 1482, 535), (1509, 500, 1545, 535),     # ALTA
             (1540, 145, 1711, 240),     # Sin plasticidad hipocampal
             (1540, 470, 1711, 565)):    # Plasticidad hipocampal normal
    d.rectangle(caja, fill=BL)
# la barra de colores quedó cortada por BAJA y ALTA: se repinta el tramo con el color de arriba y de abajo
for y0, y1 in ((175, 210), (500, 535)):
    arriba = im.getpixel((1495, y0 - 3)); abajo = im.getpixel((1495, y1 + 3))
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(arriba[k] * (1 - t) + abajo[k] * t) for k in range(3))
        d.line((1483, y, 1508, y), fill=c)


def centrado(x, y, t, f, color=NG):
    w = d.textlength(t, font=f)
    d.text((x - w / 2, y), t, font=f, fill=color)


centrado(255, 95, "Arena abierta con", B(40))
centrado(255, 142, "claves distales", B(40))
centrado(838, 40, "Día 1 · 10 min", B(40))
centrado(1263, 40, "Día 2 · 5 min", B(40))
centrado(1600, 8, "Demanda", B(38))
centrado(1600, 52, "cognitiva", B(38))
d.text((1520, 190), "Baja", font=B(40), fill=NG)
d.text((1520, 505), "Alta", font=B(40), fill=NG)
d.text((1520, 552), "depende de la", font=R(27), fill=NG)
d.text((1520, 588), "neurogénesis", font=R(27), fill=NG)
centrado(1263, 660, "N: nuevo · F: familiar", B(34))
im.save(os.path.join(IMG, "slr_esquema_grande.png"))
print("listo")

# --- esquema de los métodos del multivariado: un recorte por método, ajustado a su dibujo, para centrarlo sobre su columna
import numpy as np
m = Image.open(os.path.join(IMG, "metodos_ml.png")).convert("RGB")
a = np.asarray(m).min(axis=2) < 235
W = m.size[0]
for k in range(3):
    x0, x1 = k * W // 3, (k + 1) * W // 3
    cols = np.where(a[:, x0:x1].any(axis=0))[0]; filas = np.where(a[:, x0:x1].any(axis=1))[0]
    m.crop((x0 + cols[0] - 10, filas[0] - 10, x0 + cols[-1] + 10, filas[-1] + 10)).save(os.path.join(IMG, "metodos_ml_%d.png" % (k + 1)))
