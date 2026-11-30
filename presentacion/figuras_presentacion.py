"""Gráficos propios de la presentación (no son figuras de la tesina).
Salida en presentacion/img/. Se dibujan al doble del tamaño que ocupan en la diapositiva (1920 x 1080)."""
import os
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
S = 2  # escala de dibujo
TINTA, GRIS, GRIS_CLARO = "#1B2A41", "#5B6472", "#F1F3F6"
AZUL, ROJO, VERDE, AGUA = "#1E3CE6", "#E11E1E", "#1EA53C", "#E8ECFD"
F = "C:/Windows/Fonts/"


def fuente(px, estilo=""):
    return ImageFont.truetype(F + {"": "arial.ttf", "b": "arialbd.ttf", "i": "ariali.ttf"}[estilo], int(px * S))


def linea_temporal():
    """Diseño experimental: dos edades x tres bebidas, 25 días de exposición + 25 días solo agua."""
    W, H = 1760, 560
    im = Image.new("RGB", (W * S, H * S), "white")
    d = ImageDraw.Draw(im)

    def rect(x0, y0, x1, y1, color, r=0):
        d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=color)

    def texto(x, y, s, px, estilo="", color=TINTA, ancla="la"):
        d.text((x * S, y * S), s, font=fuente(px, estilo), fill=color, anchor=ancla)

    x0, xm, x1 = 250, 690, 1130
    for nombre, y, pds, arriba in (("Juvenil", 60, ("PD25", "PD50", "PD75"), True),
                                   ("Adulto", 350, ("PD75", "PD100", "PD125"), False)):
        texto(0, y + 45, nombre, 44, "b", ancla="lm")
        for i, c in enumerate((AZUL, ROJO, VERDE)):
            rect(x0, y + 30 * i, xm, y + 30 * (i + 1), c)
        rect(xm, y, x1, y + 90, AGUA)
        texto((xm + x1) / 2, y + 45, "Solo agua", 34, "b", ancla="mm")
        for x, pd in zip((x0, xm, x1), pds):
            if arriba:
                d.line([x * S, (y - 14) * S, x * S, y * S], fill=GRIS, width=2 * S)
                texto(x, y - 18, pd, 30, color=GRIS, ancla="mb")
            else:
                d.line([x * S, (y + 90) * S, x * S, (y + 104) * S], fill=GRIS, width=2 * S)
                texto(x, y + 108, pd, 30, color=GRIS, ancla="mt")

    # entre las dos filas: qué pasa en cada etapa
    bot = Image.open(os.path.join(IMG, "botellas_control.png")).convert("RGB")
    bot = bot.resize((int(150 * S), int(150 * S * bot.height / bot.width)), Image.LANCZOS)
    im.paste(bot, (int(24 * S), int(168 * S)))
    texto((x0 + xm) / 2, 222, "25 días de exposición", 32, "b", ancla="ma")
    texto((x0 + xm) / 2, 266, "dos botellas, acceso libre", 28, color=GRIS, ancla="ma")
    texto((xm + x1) / 2, 222, "25 días sin endulzantes", 32, "b", ancla="ma")
    texto((xm + x1) / 2, 266, "todos toman solo agua", 28, color=GRIS, ancla="ma")

    # de las dos filas a las mediciones
    for y in (105, 395):
        d.line([x1 * S, y * S, 1190 * S, y * S], fill=GRIS, width=4 * S)
    d.line([1190 * S, 103 * S, 1190 * S, 397 * S], fill=GRIS, width=4 * S)
    d.line([1190 * S, 250 * S, 1250 * S, 250 * S], fill=GRIS, width=4 * S)
    d.polygon([(1250 * S, 236 * S), (1274 * S, 250 * S), (1250 * S, 264 * S)], fill=GRIS)

    rect(1284, 70, 1760, 430, GRIS_CLARO, r=24)
    texto(1320, 100, "Al final se mide todo", 36, "b")
    for i, (s, est) in enumerate((("Open field", "i"), ("NOR", ""), ("SLR", ""), ("Inmunocitoquímica", ""))):
        y = 170 + 56 * i
        d.ellipse([1322 * S, (y + 12) * S, 1334 * S, (y + 24) * S], fill=TINTA)
        texto(1350, y, s, 30, est)
    texto(1350, 170 + 56 * 3 + 40, "PCNA y DCX en el giro dentado", 24, color=GRIS)

    # referencias de color
    x = x0
    for c, s in ((AZUL, "Agua (control)"), (ROJO, "Sacarosa 10% + agua"), (VERDE, "Extracto de stevia 4% + agua")):
        rect(x, 506, x + 30, 536, c, r=4)
        texto(x + 44, 521, s, 28, ancla="lm")
        x += 44 + d.textlength(s, font=fuente(28)) / S + 56

    im.save(os.path.join(IMG, "diseno_linea_temporal.png"))


if __name__ == "__main__":
    linea_temporal()
    print("listo")
