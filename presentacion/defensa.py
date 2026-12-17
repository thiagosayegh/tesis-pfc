"""Presentación de la defensa del PFC. Genera presentacion/Defensa PFC - Thiago Sayegh.pptx

Criterio de diseño: título corto, una frase con la idea, la figura grande y, al costado, lo que hay que mirar.
Sin tarjetas ni recuadros de color. El color se usa solo para los grupos (azul control, rojo sacarosa, verde stevia).
Las figuras van tal como están en la tesina (sin tocar sus colores). Para señalar las barras de las que se habla,
`foco` dibuja un marco fino alrededor de ellas (es una forma de PowerPoint: se puede mover o borrar).
Todo el texto tiene que leerse proyectado: nada por debajo de 13 pt y sin grises claros.
Los números salen de la tesina entregada (entregas/tesina 20261028.pdf)."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
SERIF, SANS = "Georgia", "Franklin Gothic Book"
NEGRO, GRIS, CLARO, TENUE = RGBColor(0x14, 0x14, 0x14), RGBColor(0x3A, 0x3A, 0x3A), RGBColor(0xBE, 0xBE, 0xBE), RGBColor(0x9A, 0x9A, 0x9A)
AZUL, ROJO, VERDE = RGBColor(0, 0, 255), RGBColor(255, 0, 0), RGBColor(0, 150, 0)
SECCIONES = ["Problema", "Diseño", "Consumo", "Open field", "NOR", "SLR", "Neurogénesis", "Multivariado", "Conclusiones"]
GRUPOS3 = ((AZUL, "Control"), (ROJO, "Sacarosa"), (VERDE, "Stevia"))
SIN_MAYUS = ("d-SLR", "s-SLR", "p ", "n ", "mL", "µ")
MARCAR = False  # True: dibuja un marco alrededor de las barras de `foco` (queda desprolijo donde hay puntos o corchetes)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
N = [0]


# ------------------------------------------------------------------ piezas
def inicial(t):
    """primera letra en mayúscula, salvo en los nombres que se escriben en minúscula (d-SLR, s-SLR, p, n)"""
    if t.startswith(SIN_MAYUS):
        return t
    for i, c in enumerate(t):
        if c.isalpha():
            return t[:i] + c.upper() + t[i + 1:] if c.islower() else t
        if c.isdigit():
            return t
    return t


def texto(s, x, y, w, h, partes, tam, fuente=SANS, color=NEGRO, alin=PP_ALIGN.LEFT, interlinea=1.08, ancla=MSO_ANCHOR.TOP, tras=0, mayus=True):
    """partes: cadena o lista de (texto, {negrita, cursiva, color, tam, fuente}); '\\n' separa párrafos.
    Cada párrafo empieza con mayúscula (mayus=False lo evita, p. ej. en el título partido en renglones)."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap, tf.vertical_anchor = True, ancla
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    if isinstance(partes, str):
        partes = [(partes, {})]
    p = tf.paragraphs[0]

    def prep(p):
        p.alignment, p.line_spacing, p.space_after = alin, interlinea, Pt(tras)
    prep(p)
    comienzo = True
    for t, f in partes:
        for i, tr in enumerate(t.split("\n")):
            if i:
                p = tf.add_paragraph()
                prep(p)
                comienzo = True
            if not tr:
                continue
            if comienzo and mayus:
                tr = inicial(tr)
            comienzo = False
            r = p.add_run()
            r.text = tr
            r.font.name, r.font.size = f.get("fuente", fuente), Pt(f.get("tam", tam))
            r.font.bold, r.font.italic = f.get("negrita", False), f.get("cursiva", False)
            r.font.color.rgb = f.get("color", color)
    return tb


def linea(s, x0, y0, x1, y1, color=NEGRO, grosor=0.75, flecha=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
    c.line.color.rgb, c.line.width = color, Pt(grosor)
    c.shadow.inherit = False
    if flecha:
        ln = c.line._get_or_add_ln()
        ln.append(etree.SubElement(ln, qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def caja(s, x, y, w, h, relleno=None, borde=None, grosor=0.75):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.shadow.inherit = False
    if relleno is None:
        r.fill.background()
    else:
        r.fill.solid()
        r.fill.fore_color.rgb = relleno
    if borde is None:
        r.line.fill.background()
    else:
        r.line.color.rgb, r.line.width = borde, Pt(grosor)
    return r


ICONOS = {"Open field": "of_zonas", "NOR": "icono_nor", "SLR": "icono_slr", "Neurogénesis": "icono_ihc"}


def base(titulo, idea, seccion, notas_orador="", icono=None, tam_titulo=36, ancho=11.9, tam_idea=21):
    """icono: imagen chica arriba a la derecha que recuerda de qué prueba se está hablando"""
    N[0] += 1
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if icono:
        ruta = os.path.join(IMG, icono + ".png")
        iw, ih = Image.open(ruta).size
        k = min(1.75 / iw, 1.3 / ih)
        s.shapes.add_picture(ruta, Inches(12.63 - iw * k), Inches(0.38), width=Inches(iw * k))
        ancho = 12.63 - iw * k - 0.7 - 0.3
    texto(s, 0.7, 0.45, ancho, 0.7, titulo, tam_titulo, fuente=SERIF)
    if idea:
        texto(s, 0.7, 1.2, ancho, 0.8, idea, tam_idea, color=GRIS, interlinea=1.1)
    partes = []
    for i, sec in enumerate(SECCIONES):
        partes.append((sec, {"color": NEGRO if sec == seccion else TENUE, "negrita": sec == seccion}))
        if i < len(SECCIONES) - 1:
            partes.append(("   ·   ", {"color": TENUE}))
    texto(s, 0.7, 7.1, 11.0, 0.25, partes, 11)
    texto(s, 12.0, 7.1, 0.63, 0.25, str(N[0]), 11, color=GRIS, alin=PP_ALIGN.RIGHT)
    if notas_orador:
        s.notes_slide.notes_text_frame.text = notas_orador
    return s



def barras(im):
    """cajas (x0, y0, x1, y1) de las barras azules, rojas y verdes de un gráfico, de izquierda a derecha"""
    a = np.asarray(im.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    out = []
    for m in ((b > 200) & (r < 70) & (g < 70), (r > 200) & (g < 70) & (b < 70), (g > 150) & (r < 80) & (b < 80)):
        lab, n = ndi.label(ndi.binary_opening(m, iterations=2))
        for sl in ndi.find_objects(lab):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if w >= 35 and h >= 8 and w * h >= 900:
                out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    return sorted(out)


def marcos(ruta, foco):
    """rectángulos (en píxeles) que encierran las barras de `foco` con su barra de error; las contiguas se unen"""
    im = Image.open(ruta).convert("RGB")
    a = np.asarray(im).astype(int)
    oscuro = (a.max(axis=2) < 95)
    bs = barras(im)
    assert max(foco) < len(bs), (ruta, len(bs), foco)
    piso = int(np.median([b[3] for b in bs]))  # línea de base: donde terminan las barras positivas

    def extremo(xc, y, paso):
        vacias = 0
        ult = y
        while 0 <= y < a.shape[0] and vacias < 7:
            if oscuro[y, max(xc - 7, 0):xc + 8].any():
                ult, vacias = y, 0
            else:
                vacias += 1
            y += paso
        return ult

    rs = []
    for i in sorted(foco):
        x0, y0, x1, y1 = bs[i]
        xc = (x0 + x1) // 2
        arriba = extremo(xc, y0 - 1, -1)
        abajo = extremo(xc, y1, 1) if y1 > piso + 6 else max(y1, piso)
        if rs and x0 - rs[-1][2] < 14:
            rs[-1] = [rs[-1][0], min(rs[-1][1], arriba), x1, max(rs[-1][3], abajo)]
        else:
            rs.append([x0, arriba, x1, abajo])
    return rs


def figura(s, nombre, x, y, w, h, foco=None):
    """coloca la imagen centrada dentro de la caja (x, y, w, h) sin deformarla; `foco` enmarca esas barras"""
    ruta = os.path.join(IMG, nombre + ".png")
    iw, ih = Image.open(ruta).size
    k = min(w / iw, h / ih)
    xi, yi = x + (w - iw * k) / 2, y + (h - ih * k) / 2
    s.shapes.add_picture(ruta, Inches(xi), Inches(yi), width=Inches(iw * k))
    if foco and MARCAR:
        m = 0.07
        for x0, y0, x1, y1 in marcos(ruta, foco):
            caja(s, xi + x0 * k - m, yi + y0 * k - m, (x1 - x0) * k + 2 * m, (y1 - y0) * k + 2 * m, borde=NEGRO, grosor=2.25)


def leyenda(s, x, y, items=GRUPOS3):
    for i, (c, t) in enumerate(items):
        caja(s, x + i * 1.42, y + 0.06, 0.18, 0.18, relleno=c)
        texto(s, x + 0.26 + i * 1.42, y, 1.15, 0.3, t, 15)


def apuntes(s, items, x=8.2, y=2.25, w=4.43, tam=16, sep=12):
    """columna de apoyo: (encabezado, color, cuerpo) por cada cosa que hay que mirar"""
    partes = []
    for i, (enc, col, cuerpo) in enumerate(items):
        partes.append((("\n" if i else "") + enc, {"color": col or NEGRO, "tam": tam + 2, "negrita": True}))
        partes.append(("\n" + cuerpo, {"tam": tam, "color": NEGRO}))
    tb = texto(s, x, y, w, 4.2, partes, tam, interlinea=1.08)
    for j, p in enumerate(tb.text_frame.paragraphs):
        p.space_after = Pt(sep if j % 2 else 2)


def pie(s, t):
    texto(s, 0.7, 6.42, 11.9, 0.6, t, 13, color=GRIS, ancla=MSO_ANCHOR.BOTTOM, interlinea=1.05)


def tira_nor(s, ensayo, iti):
    """arriba a la derecha: foto de T1 → flecha con el intervalo → foto del ensayo de elección"""
    w, h, x0, y0 = 1.55, 1.25, 8.45, 0.3
    for k, (foto, rot) in enumerate((("nor_foto_t1", "T1"), ("nor_foto_" + ensayo.lower(), ensayo))):
        x = x0 + k * (w + 1.08)
        s.shapes.add_picture(os.path.join(IMG, foto + ".png"), Inches(x), Inches(y0), width=Inches(w), height=Inches(h))
        texto(s, x, y0 + h + 0.03, w, 0.3, rot, 14, color=GRIS, alin=PP_ALIGN.CENTER, mayus=False)
    linea(s, x0 + w + 0.12, y0 + h / 2 + 0.12, x0 + w + 0.96, y0 + h / 2 + 0.12, grosor=1.5, flecha=True)
    texto(s, x0 + w, y0 + h / 2 - 0.3, 1.08, 0.35, "ITI " + iti, 14, alin=PP_ALIGN.CENTER, mayus=False)


def ene(s, t, x=8.35, y=0.98):
    """el n de la diapositiva, a la vista (junto a la leyenda de colores y no en el pie)"""
    texto(s, x, y, 4.28, 0.3, [(t, {"negrita": True})], 15, mayus=False)


def eje_fichas(s, columnas, rotulo_eje, fichas, bandas=(), veredicto="", yv=5.5):
    """conclusiones de una prueba: las columnas se ordenan sobre un eje (tiempo, demanda cognitiva, etapas) y en cada una van
    las fichas de los grupos: (signo, nombre, color, detalle). El recuadro lleva el color del grupo si hay cambio y gris si no lo hay.
    `bandas`: fichas que ocupan todo el ancho. `veredicto`: la frase para llevarse, en negrita, al pie."""
    paso = 11.93 / len(columnas)
    w = min(paso - 0.35, 4.9)
    for j, (a, b) in enumerate(columnas):
        x = 0.7 + j * paso
        texto(s, x, 1.3, paso - 0.25, 0.72, a, 21, fuente=SERIF, ancla=MSO_ANCHOR.BOTTOM, interlinea=1.0)
        texto(s, x, 2.05, paso - 0.25, 0.3, b, 15, color=GRIS)
    ye = 2.45
    linea(s, 0.7, ye, 12.63, ye, grosor=1.5, flecha=bool(rotulo_eje))  # sin rótulo, las columnas no tienen orden
    texto(s, 8.6, ye + 0.05, 4.03, 0.25, rotulo_eje, 13, color=GRIS, alin=PP_ALIGN.RIGHT, mayus=False)

    def ficha(x, y, ancho_f, alto, signo, nombre, color, det, centrada=False):
        cambio = signo != "="
        caja(s, x, y, ancho_f, alto, borde=color if cambio else CLARO, grosor=1.75 if cambio else 1.25)
        if centrada:
            texto(s, x, y, ancho_f, alto, [(signo + "   ", {"negrita": True, "color": color if cambio else GRIS, "tam": 22}),
                                           (nombre, {"negrita": True, "color": color}), (det, {})], 18, alin=PP_ALIGN.CENTER,
                  ancla=MSO_ANCHOR.MIDDLE, mayus=False)
            return
        texto(s, x + 0.1, y, 0.5, alto, [(signo, {"negrita": True})], 28, color=color if cambio else GRIS, alin=PP_ALIGN.CENTER,
              ancla=MSO_ANCHOR.MIDDLE, mayus=False)
        texto(s, x + 0.68, y, ancho_f - 0.78, alto, [(nombre + "\n", {"negrita": True, "color": color, "tam": 18}), (det, {"tam": 14, "color": GRIS})],
              18, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.0, mayus=False)

    y0 = ye + 0.4
    for j, lista in enumerate(fichas):
        for i, f in enumerate(lista):
            ficha(0.7 + j * paso, y0 + i * 0.86, w, 0.74, *f)
    yb = y0 + max(len(lista) for lista in fichas) * 0.86 + 0.05
    for k, f in enumerate(bandas):
        ficha(0.7, yb + k * 0.68, 11.93, 0.56, *f, centrada=True)
    if veredicto:
        linea(s, 0.7, yv, 3.2, yv)
        texto(s, 0.7, yv + 0.12, 11.93, 1.1, [("→  ", {}), (veredicto, {"negrita": True})], 22, interlinea=1.1)


def resultado(titulo, idea, seccion, fig, items, pie_t="", foco=None, ley=GRUPOS3, notas_orador="", caja_fig=(0.7, 2.05, 7.2, 4.15), icono="",
              tam_titulo=36, ancho=11.9, n=None, y_apuntes=None):
    if not notas_orador:  # si no hay notas propias, el guion es lo mismo que se ve: la idea y cada apunte
        notas_orador = " ".join([idea] + ["%s: %s" % (e, inicial(c)) for e, _, c in items])
    s = base(titulo, idea, seccion, notas_orador, icono=ICONOS.get(seccion) if icono == "" else icono, tam_titulo=tam_titulo, ancho=ancho)
    figura(s, fig, *caja_fig, foco=foco)
    y = 2.1
    if ley:
        leyenda(s, 8.2, y, ley)
        linea(s, 8.2, y + 0.48, 12.63, y + 0.48, color=CLARO)
        y += 0.68
    if n:
        ene(s, n, 8.2, y - 0.04)
        y += 0.44
    if items:
        apuntes(s, items, y=y_apuntes or y)
    if pie_t:
        pie(s, pie_t)
    return s



def renglones(s, filas, x=0.7, y=2.3, w=11.4, paso=1.05, tam=26, tam2=18, numerar=False):
    """afirmaciones grandes, una por renglón, con una aclaración debajo"""
    for i, (a, b) in enumerate(filas):
        x2 = x
        if numerar:
            texto(s, x, y + i * paso, 0.6, 0.5, str(i + 1), tam, fuente=SERIF, color=GRIS)
            x2 = x + 0.65
        texto(s, x2, y + i * paso, w, paso, [(a, {"fuente": SERIF, "tam": tam})] + ([("\n" + b, {"tam": tam2, "color": GRIS})] if b else []),
              tam, interlinea=1.1)


def puntos(s, items, y=2.1, tam=17, cierre=None, w=11.93, sep=9, tam_cierre=None):
    """viñetas de texto: (encabezado en negrita, texto, cita en gris); `cierre` va al pie, en negrita"""
    partes = []
    for i, (enc, cuerpo, cita) in enumerate(items):
        partes.append((("\n" if i else "") + (enc + ": " if enc else ""), {"negrita": True}))
        partes.append((cuerpo, {}))
        if cita:
            partes.append(("  " + cita, {"color": GRIS, "tam": tam - 3}))
    tb = texto(s, 0.7, y, w, 3.6, partes, tam, interlinea=1.08)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(sep)
    if cierre:
        linea(s, 0.7, 5.72, 3.2, 5.72)
        texto(s, 0.7, 5.82, w, 0.9, [(cierre, {"negrita": True})], tam_cierre or tam, interlinea=1.08)


def tabla(s, cols, filas, x=0.7, y=2.2, ancho_rot=3.0, ancho=1.18, alto=0.72, tam=28):
    """cuadro de flechas: filas = (rótulo, color, [celdas])"""
    for j, c in enumerate(cols):
        texto(s, x + ancho_rot + j * ancho, y, ancho, 0.75, c, 16, color=NEGRO, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM, interlinea=1.0)
    linea(s, x, y + 0.86, x + ancho_rot + len(cols) * ancho, y + 0.86, color=NEGRO, grosor=1)
    for i, (rot, col, celdas) in enumerate(filas):
        yy = y + 0.95 + i * alto
        texto(s, x, yy, ancho_rot, alto, [(rot, {"negrita": True})], 20, color=col, ancla=MSO_ANCHOR.MIDDLE)
        for j, c in enumerate(celdas):
            chico = len(c) > 2
            texto(s, x + ancho_rot + j * ancho, yy, ancho, alto, c, 14 if chico else tam, color=GRIS if chico else NEGRO,
                  alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE)
        linea(s, x, yy + alto, x + ancho_rot + len(cols) * ancho, yy + alto, color=CLARO)


OF = [("Open field", {"cursiva": True})]

# =============================================================== 1. apertura
s = prs.slides.add_slide(prs.slide_layouts[6])
N[0] += 1
texto(s, 0.9, 0.9, 9, 0.3, "Proyecto Final de Carrera  ·  Bioingeniería  ·  ITBA", 15, color=GRIS)
texto(s, 0.9, 1.75, 10.6, 2.7,
      [("Efectos neurobiológicos a largo plazo\nde la exposición a ", {}), ("Stevia rebaudiana", {"cursiva": True}),
       ("\ndurante la etapa juvenil y la adultez", {})], 44, fuente=SERIF, interlinea=1.1, mayus=False)
linea(s, 0.9, 4.75, 3.4, 4.75, grosor=1)
texto(s, 0.9, 5.0, 8, 0.4, "Thiago Sayegh", 22)
texto(s, 0.9, 5.5, 9, 0.7, "Tutora: Dra. María Sol Kruse\nLaboratorio de Neurobiología, IByME-CONICET", 17, color=GRIS, interlinea=1.25)
s.shapes.add_picture(os.path.join(IMG, "logo_itba.png"), Inches(10.05), Inches(6.2), height=Inches(0.72))
s.shapes.add_picture(os.path.join(IMG, "logo_ibyme.png"), Inches(11.45), Inches(6.2), height=Inches(0.72))
s.notes_slide.notes_text_frame.text = ("Presentarme y agradecer al jurado. En una frase: comparé qué deja en la conducta y en el cerebro haber tomado "
                                       "stevia o azúcar, de joven o de adulto, cuando ya se dejó de consumirlos.")

s = base("Consumo de azúcar: un problema de salud pública", "El consumo excesivo de azúcar constituye un importante problema de salud pública en Argentina.", "Problema",
         "Tres números para dimensionarlo. 35 cucharaditas por día en el argentino promedio. 127 litros de bebidas azucaradas por año en "
         "niños y adolescentes. Más de 4.400 muertes anuales atribuibles a esas bebidas.")
for i, (n, a, b) in enumerate((("35", "cucharaditas de azúcar por día", "consume el argentino promedio"),
                               ("127 L", "de bebidas azucaradas por año", "toman los niños y adolescentes"),
                               ("4.400", "muertes por año, o más", "atribuibles a las bebidas azucaradas"))):
    x = 0.7 + i * 4.1
    if i:
        linea(s, x - 0.35, 2.7, x - 0.35, 5.2, color=CLARO)
    texto(s, x, 2.55, 3.6, 1.3, n, 72, fuente=SERIF)
    texto(s, x, 4.05, 3.6, 1.4, [(a + "\n", {"tam": 21}), (b, {"tam": 17, "color": GRIS})], 21, interlinea=1.2)
pie(s, "Fuentes: Fundación Argentina de Diabetes; ENNyS 2 (2018–2019); Alcaraz et al., BMJ Open, 2023.")

s = base("Antecedentes: efectos neurobiológicos a largo plazo de la sacarosa",
         "En ratas, la exposición a sacarosa durante la etapa juvenil puede inducir alteraciones neuroconductuales que persisten en la adultez.", "Problema",
         "Esto ya está descripto, en parte por este mismo laboratorio. Después vienen los edulcorantes y la stevia.", tam_titulo=27)
renglones(s, (("Aumento de la conducta de tipo ansioso, del miedo condicionado y de la frustración", "Kruse et al., 2019"),
              ("Alteraciones de la memoria de reconocimiento", "Coirini et al., 2022"),
              ("Déficit en la separación de patrones espaciales y disminución de la proliferación celular en el giro dentado", "Reichelt et al., 2016")),
          y=2.25, paso=1.12, tam=21)

s = base("Edulcorantes", "El mercado de los edulcorantes crece día a día para sustituir el azúcar.", "Problema",
         "Todavía no hablo de la stevia: primero, los edulcorantes en general. Se usan cada vez más para reemplazar el azúcar, y la población "
         "más joven no está exenta: en Estados Unidos, uno de cada cuatro niños ya los consume, y el consumo infantil se triplicó entre 1999 y 2012. "
         "Cierre: dentro de los edulcorantes, la stevia es la que se percibe como más saludable.")
s.shapes.add_picture(os.path.join(IMG, "edulcorantes.jpg"), Inches(0.7), Inches(2.25), width=Inches(6.1))
renglones(s, (("+200%", "aumento del consumo de edulcorantes en niños entre 1999 y 2012"),
              ("1 de cada 4 niños", "consume edulcorantes; en adultos, 4 de cada 10")), x=7.2, y=2.2, w=5.4, paso=1.45, tam=30, tam2=18)
texto(s, 0.7, 5.05, 11.9, 0.6, "La población más joven no está exenta de este fenómeno.", 24, fuente=SERIF)
texto(s, 0.7, 5.65, 11.9, 0.6, [("Dentro de los edulcorantes, la stevia es la que se percibe como más saludable.", {"negrita": True})], 21)
pie(s, "Datos de Estados Unidos (NHANES). Fuente: Sylvetsky et al., J Acad Nutr Diet, 2017. Foto: Evan-Amos, Wikimedia Commons (dominio público).")

s = base("Sacarosa y stevia: propiedades biológicas diferenciales",
         [("La stevia se percibe como saludable por su origen natural: se obtiene de las hojas de ", {}),
          ("Stevia rebaudiana", {"cursiva": True}), (" Bertoni, una planta herbácea perenne perteneciente a la familia Asteraceae.", {})], "Problema",
         "Se eligió la stevia porque, dentro de los edulcorantes, es una de las que se perciben como más saludables, por su origen natural. "
         "Frente a la sacarosa: es prácticamente no calórica, tiene potenciales efectos antihiperglucemiantes y se le describen experimentalmente "
         "propiedades antioxidantes y antiinflamatorias.", tam_titulo=34, tam_idea=19)
for j, (t, c) in enumerate((("Sacarosa", ROJO), ("Stevia", VERDE))):
    texto(s, 4.3 + j * 4.25, 2.55, 4.0, 0.5, [(t, {"negrita": True})], 22, color=c)
linea(s, 0.7, 3.05, 12.63, 3.05, grosor=1)
for i, (a, b, c) in enumerate((("Origen", [("Disacárido de origen vegetal", {})], [("Extracto de ", {}), ("Stevia rebaudiana", {"cursiva": True})]),
                               ("Aporte energético", [("Calórico", {})], [("Prácticamente no calórico", {})]),
                               ("Efectos sobre la glucemia", [("Incremento de la glucemia posprandial", {})], [("Potenciales efectos antihiperglucemiantes", {})]),
                               ("Otras propiedades biológicas", [("Su consumo excesivo se asocia con alteraciones metabólicas e inflamación", {})],
                                [("Propiedades antioxidantes y antiinflamatorias", {})]))):
    y = 3.13 + i * 0.8
    texto(s, 0.7, y, 3.5, 0.74, a, 20, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.0)
    texto(s, 4.3, y, 4.0, 0.74, b, 17, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05)
    texto(s, 8.55, y, 4.08, 0.74, c, 17, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05)
    linea(s, 0.7, y + 0.77, 12.63, y + 0.77, color=CLARO)
pie(s, "Fuentes: Farhat et al., Nutrients, 2021; Chatsudthipong y Chatsudthipong, 2009; Anton et al., 2010; Prata et al., 2017.")

s = base("Antecedentes: efectos neuroconductuales de la stevia", "Menos se sabe de los efectos neuroconductuales de la stevia.", "Problema",
         "Esta diapositiva establece el vacío de conocimiento que justifica la tesina. Sobre la memoria, los resultados son dispares: la exposición "
         "temprana a edulcorantes no calóricos, entre ellos la stevia, altera la memoria dependiente del hipocampo (Tsan et al., 2022), pero los "
         "esteviósidos tienen efectos antiamnésicos en ratas tratadas con escopolamina (Sharma et al., 2010). En ratas diabéticas revierte conductas "
         "de tipo ansioso y déficits de memoria (Khakpai et al., 2023) y activa circuitos de recompensa (Salinas-Velarde et al., 2021). En el "
         "laboratorio: en hembras, efectos persistentes sobre la fertilidad y menos conducta de tipo ansioso (Kruse et al., 2025); en machos, la "
         "exposición aguda no modificó la conducta de tipo ansioso ni la memoria (Coirini et al., 2023). En machos y a largo plazo, casi no hay datos.",
         tam_titulo=32)
puntos(s, (("Memoria", "resultados dispares: algunos estudios muestran que la exposición temprana a edulcorantes no calóricos, entre ellos la "
            "stevia, altera la memoria dependiente del hipocampo; otros describen efectos antiamnésicos.", "Tsan et al., 2022; Sharma et al., 2010"),
           ("Conducta de tipo ansioso", "en ratas diabéticas, revierte conductas de tipo ansioso y déficits de memoria.", "Khakpai et al., 2023"),
           ("Recompensa", "activa circuitos cerebrales de recompensa.", "Salinas-Velarde et al., 2021"),
           ("Estudios del laboratorio", "en hembras, efectos persistentes sobre la función reproductiva y la conducta; en machos, la exposición aguda "
            "no modificó la conducta de tipo ansioso ni la memoria.", "Kruse et al., 2025; Coirini et al., 2023")), y=2.05, tam=18, sep=10,
       cierre="Sin embargo, sus efectos neurobiológicos a largo plazo en machos han sido escasamente explorados.", tam_cierre=21)

s = base("Preguntas de investigación", "", "Problema", "Las preguntas del trabajo.")
renglones(s, (("¿La exposición a stevia induce modificaciones neurobiológicas que persisten tras la interrupción de su consumo?", ""),
              ("¿Los efectos neuroconductuales de la stevia son comparables a los inducidos por la sacarosa?", ""),
              ("¿La exposición a stevia modifica los procesos de proliferación celular y neurogénesis hipocampal a largo plazo?", ""),
              ("¿La magnitud y la naturaleza de estos efectos dependen de la edad de exposición?", "")), y=1.9, paso=1.15, tam=24, numerar=True)

s = base("Hipótesis y objetivos", "", "Problema",
         "Primero la hipótesis; después el objetivo general y los específicos. El último objetivo es el aporte de bioingeniería.")
texto(s, 0.7, 1.45, 11.9, 1.1, [("Hipótesis de trabajo\n", {"tam": 17, "negrita": True}),
                                ("El consumo de ", {"fuente": SERIF}), ("Stevia rebaudiana", {"fuente": SERIF, "cursiva": True}),
                                (" durante etapas tempranas del desarrollo no reproducirá los efectos adversos de la sacarosa sobre la conducta y "
                                 "la neurogénesis hipocampal, pudiendo ejercer efectos neutros o incluso beneficiosos debido a las propiedades "
                                 "hipoglucemiantes y antiinflamatorias de los glucósidos de esteviol.", {"fuente": SERIF})], 18, interlinea=1.1)
texto(s, 0.7, 3.25, 11.9, 0.9, [("Objetivo general\n", {"tam": 17, "negrita": True}),
                                ("Evaluar los efectos neurobiológicos a largo plazo de la exposición a stevia durante la etapa juvenil y la adultez, y "
                                 "compararlos con los inducidos por la sacarosa.", {"fuente": SERIF})], 18, interlinea=1.1)
texto(s, 0.7, 4.32, 11.9, 0.35, [("Objetivos específicos", {"negrita": True})], 17)
linea(s, 0.7, 4.7, 12.63, 4.7, color=CLARO)
for k, t in enumerate(("Caracterizar el consumo y la preferencia por las soluciones endulzadas.", "Evaluar la conducta de tipo ansioso.",
                       "Estudiar la memoria de reconocimiento.", "Evaluar la capacidad de separación de patrones espaciales.",
                       "Analizar marcadores celulares asociados con la neurogénesis hipocampal.",
                       "Identificar perfiles conductuales mediante herramientas de análisis multivariado y aprendizaje automático.")):
    texto(s, 0.7 + (k // 3) * 6.05, 4.8 + (k % 3) * 0.6, 5.8, 0.7, t, 16, interlinea=1.05)

# ================================================================ 2. diseño
s = base("Diseño experimental", "Dos edades de exposición y tres bebidas. Las pruebas se realizan 25 días después del último consumo.", "Diseño",
         "Ratas macho Sprague-Dawley. Juveniles desde el día postnatal 25 y adultos desde el 75. Agua sola, o agua más sacarosa al 10% o "
         "extracto de stevia al 4%, con acceso libre, durante 25 días; durante ese período se registra la ingesta de líquidos. Después, "
         "25 días de solo agua, y recién ahí las pruebas de conducta y la inmunohistoquímica. La sacarosa se utilizó como tratamiento de referencia, "
         "por sus efectos neurobiológicos previamente descritos.")
X0, XM, X1, ALTO = 2.6, 5.5, 8.4, 0.16
for nombre, sub, y, pds in (("Juvenil", "exposición desde PD25", 3.05, ("PD25", "PD50", "PD75")),
                            ("Adulto", "exposición desde PD75", 4.75, ("PD75", "PD100", "PD125"))):
    texto(s, 0.7, y - 0.06, 1.8, 0.35, nombre, 22, fuente=SERIF)
    texto(s, 0.7, y + 0.33, 1.9, 0.25, sub, 13, color=GRIS)
    for i, c in enumerate((AZUL, ROJO, VERDE)):
        caja(s, X0, y + i * ALTO, XM - X0, ALTO, relleno=c)
    caja(s, XM, y, X1 - XM, 3 * ALTO, borde=GRIS)
    texto(s, XM, y, X1 - XM, 3 * ALTO, "solo agua", 17, color=GRIS, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE)
    for x, pd in zip((X0, XM, X1), pds):
        linea(s, x, y + 3 * ALTO, x, y + 3 * ALTO + 0.1, color=GRIS)
        texto(s, x - 0.5, y + 3 * ALTO + 0.13, 1.0, 0.25, pd, 14, color=GRIS, alin=PP_ALIGN.CENTER)
for xa, xb, t in ((X0, XM, "25 días de exposición"), (XM, X1, "25 días sin endulzantes")):
    linea(s, xa + 0.04, 2.72, xb - 0.04, 2.72)
    linea(s, xa + 0.04, 2.72, xa + 0.04, 2.82)
    linea(s, xb - 0.04, 2.72, xb - 0.04, 2.82)
    texto(s, xa, 2.34, xb - xa, 0.3, t, 17, alin=PP_ALIGN.CENTER)
for i, (c, t) in enumerate(((AZUL, "Agua (control)"), (ROJO, "Sacarosa 10% + agua"), (VERDE, "Extracto de stevia 4% + agua"))):
    xl = (0.7, 2.95, 5.75)[i]
    caja(s, xl, 6.12, 0.18, 0.18, relleno=c)
    texto(s, xl + 0.27, 6.06, 3.2, 0.3, t, 15)
s.shapes.add_picture(os.path.join(IMG, "botellas_control.png"), Inches(0.75), Inches(3.82), height=Inches(0.78))
texto(s, XM, 4.12, X1 - XM, 0.35, "→ se mide lo que persiste", 16, color=GRIS, alin=PP_ALIGN.CENTER)
texto(s, 1.5, 3.95, 1.1, 0.6, "dos botellas,\nacceso libre", 12, color=GRIS)
linea(s, X1, 3.05 + 1.5 * ALTO, 8.85, 3.05 + 1.5 * ALTO, color=GRIS)
linea(s, X1, 4.75 + 1.5 * ALTO, 8.85, 4.75 + 1.5 * ALTO, color=GRIS)
linea(s, 8.85, 3.05 + 1.5 * ALTO, 8.85, 4.75 + 1.5 * ALTO, color=GRIS)
linea(s, 8.85, 4.14, 9.45, 4.14, color=GRIS, flecha=True)
texto(s, 9.65, 2.36, 3.0, 0.3, "Al final, las mediciones", 17)
linea(s, 9.65, 2.78, 12.63, 2.78, color=CLARO)
for i, (a, b, cur, n) in enumerate((("Open field", "conducta tipo ansiosa", True, "n = 7–17 por grupo"),
                                    ("NOR", "memoria de reconocimiento", False, "n = 9–10 por grupo"),
                                    ("SLR", "separación de patrones", False, "n = 9–10 por grupo y tarea"),
                                    ("Inmunohistoquímica", "PCNA o Ki67 y DCX en el giro dentado", False, "n = 5–7 por grupo"))):
    texto(s, 9.65, 2.86 + i * 0.88, 3.0, 0.86, [(a + "\n", {"tam": 19, "cursiva": cur, "fuente": SERIF}), (b + "\n", {"tam": 13, "color": GRIS}),
                                               (n, {"tam": 15, "negrita": True})], 19, interlinea=1.05, mayus=False)
texto(s, 0.7, 6.4, 11.93, 0.3, "La sacarosa se utilizó como tratamiento de referencia por sus efectos neurobiológicos previamente descritos.", 15)
pie(s, "Protocolo aprobado por el CICUAL del IByME-CONICET (19/2025).")

s = base("Las bebidas", "", "Diseño",
         "La stevia no es un edulcorante comercial: es una decocción de hojas secas, preparada en el laboratorio, sin aditivos. "
         "Estos son los pasos. Las dos soluciones son dulces, pero solo la sacarosa aporta calorías.")
for i, (c, a, b) in enumerate(((AZUL, "Control", "agua + agua"), (ROJO, "Sacarosa", "agua + sacarosa al 10% (p/v)"),
                               (VERDE, "Stevia", "agua + extracto de stevia al 4% (v/v)"))):
    x = 0.7 + i * 4.0
    texto(s, x, 1.3, 3.9, 0.8, [(a + "\n", {"tam": 21, "fuente": SERIF, "color": c}), (b, {"tam": 17, "color": GRIS})], 21, interlinea=1.1)
linea(s, 0.7, 2.2, 12.63, 2.2, color=CLARO)
texto(s, 0.7, 2.4, 11.9, 0.4, [("Preparación del extracto de stevia", {"negrita": True})], 19)
for i, t in enumerate(("20 g de hojas secas en 1 L de agua; hervor de 10 min", "Reposo de 20 min y filtrado", "Nuevo hervor, de 45 a 50 min",
                       "Hasta reducir a 300 mL", "Alícuotas de 40 mL, llevadas a 1 L: 4% (v/v)")):
    x = 0.7 + i * 2.42
    s.shapes.add_picture(os.path.join(IMG, "decoccion_%d.jpg" % (i + 1)), Inches(x), Inches(2.9), width=Inches(2.26))
    texto(s, x, 4.25, 0.4, 0.4, str(i + 1), 20, fuente=SERIF, color=GRIS)
    texto(s, x + 0.35, 4.27, 1.91, 1.1, t, 16, interlinea=1.08)
    if i:
        linea(s, x - 0.14, 3.54, x - 0.04, 3.54, color=GRIS, flecha=True)
texto(s, 0.7, 5.55, 11.9, 0.7, [("El extracto acuoso de ", {"negrita": True}), ("Stevia rebaudiana", {"negrita": True, "cursiva": True}), (" es rico en glucósidos de esteviol, principalmente esteviósido y rebaudiósido A, contiene compuestos fenólicos, entre ellos flavonoides y taninos, y presenta una elevada actividad antioxidante.", {})], 18)
pie(s, "Hojas secas de Caña Dulce (San Ignacio, Misiones). Fotos: Laboratorio de Neurobiología, IByME-CONICET.")

# =============================================================== 3. consumo
s = base("Consumo de bebidas", "Prefieren lo dulce: los animales eligen beber la solución endulzada.", "Consumo",
         "Antes de los números, esto: los animales van a la botella endulzada. Con eso entramos a los resultados de consumo.")
s.shapes.add_movie(os.path.join(AQUI, "videos", "preferencia.mp4"), Inches(0.7), Inches(2.0), Inches(2.6), Inches(4.6),
                   poster_frame_image=os.path.join(IMG, "preferencia_poster.png"), mime_type="video/mp4")
apuntes(s, (("Registro", None, "volumen consumido de cada botella, por caja, en relación con el peso de los animales (mL por gramo por día)."),),
        x=3.9, y=2.2, w=8.7, tam=20, sep=16)
pie(s, "Video: Laboratorio de Neurobiología, IByME-CONICET.")

s = base("Consumo durante el tratamiento", "Los animales prefirieron las bebidas endulzadas por sobre el agua.", "Consumo",
         "Leer primero los ejes: días postnatales y consumo por gramo de peso. Izquierda juveniles, derecha adultos. "
         "Ojo con la escala: la de los juveniles llega a 1 y la de los adultos a 0,3.")
figura(s, "consumo_curso", 0.7, 1.85, 11.9, 3.3)
for i, it in enumerate((("Sacarosa", ROJO, "muy por encima del agua del control, en las dos edades y todos los días."),
                        ("Stevia", VERDE, "por encima del control solo al principio: PD27 en juveniles y PD89 en adultos."))):
    apuntes(s, (it,), x=0.7 + i * 6.05, y=5.2, w=5.7)
pie(s, "ANOVA de medidas repetidas de dos vías, interacción tratamiento × tiempo: juvenil F(44, 288) = 5,341; adulto F(44, 330) = 2,339; p < 0,0001. Media ± SEM.")
ene(s, "n = 7 cajas por grupo", 10.2, 0.62)
resultado("Dosis según la edad", "Los juveniles consumieron entre 2,4 y 2,8 veces más solución de sacarosa o de stevia por unidad de peso corporal.", "Consumo", "consumo_promedio",
          (("Sacarosa", ROJO, "54 g/kg por día (juvenil) y 23 (adulto). Supera el máximo recomendado: en una persona, 12 veces (juvenil) y 5 veces (adulto)."),
           ("Stevia", VERDE, "20 mg/kg por día de esteviol (juvenil) y 7 (adulto). No supera la IDA: en una persona, 0,8 veces (juvenil) y 0,3 veces (adulto)."),
           ("Valores de referencia", None, "Azúcares libres (OMS): menos del 10% de la energía, unos 50 g por día (0,7 g/kg). "
            "IDA de la stevia (EFSA): 4 mg de esteviol/kg por día.")),
          "Promedio del período de tratamiento. ANOVA de dos vías, interacción edad × tratamiento: F(1, 64) = 63,19; p < 0,0001. "
          "Dosis humana equivalente: dosis en rata × 6/37 (FDA, 2005). IDA de glucósidos de esteviol: 4 mg/kg por día (EFSA, 2010); OMS: azúcares libres < 10% de la energía (2015), adulto de 70 kg.",
          ley=None, n="n = 7 cajas por grupo",
          notas_orador="Barras con la media ± SEM, juveniles y adultos, un color por bebida. Lo que hay que destacar: por gramo de peso, los juveniles "
          "consumieron entre 2,4 y 2,8 veces más. Para llevarlo a una persona se usa la conversión por superficie corporal de la FDA (dosis en rata "
          "por 6/37). Sacarosa: 54 g/kg por día en juveniles y 23 en adultos, que en una persona equivalen a unas 12 y 5 veces el máximo de azúcares "
          "libres de la OMS. Stevia: 20 y 7 mg/kg por día de equivalentes de esteviol, que en una persona equivalen a 0,8 y 0,3 veces la IDA.")
s = resultado("Preferencia", "Los juveniles no toman más por preferencia, sino por su edad.", "Consumo", "preferencia",
          (("Sacarosa", ROJO, "0,96 en juveniles y 0,95 en adultos."),
           ("Stevia", VERDE, "0,75 en juveniles y 0,79 en adultos."),
           ("Edad", None, "sin efecto (p = 0,57).")),
          "Índice de preferencia: solución endulzada dividida por el líquido total. ANOVA de dos vías, diferencias por tratamiento: F(1, 24) = 37,80; p < 0,0001.",
          ley=((ROJO, "Sacarosa"), (VERDE, "Stevia")), caja_fig=(1.0, 2.05, 6.4, 4.15), n="n = 7 cajas por grupo", y_apuntes=4.3)
texto(s, 8.2, 3.12, 1.0, 0.7, "Índice =", 18, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
texto(s, 9.25, 3.02, 3.2, 0.35, "endulzada", 17, fuente=SERIF, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM, mayus=False)
linea(s, 9.3, 3.45, 12.4, 3.45, grosor=1)
texto(s, 9.25, 3.5, 3.2, 0.35, "endulzada + agua", 17, fuente=SERIF, alin=PP_ALIGN.CENTER, mayus=False)
texto(s, 8.2, 3.9, 4.43, 0.35, "1 = solo endulzada  ·  0,5 = le da igual", 15, color=GRIS)

resultado("Después del tratamiento", "Al retirar los endulzantes, solo los juveniles presentan alteraciones en el consumo de agua.", "Consumo", "agua",
          (("Stevia juvenil", VERDE, "Días 1 a 9: 25% menos agua que su control (p = 0,003). Días 11 a 25: 25% más (p = 0,00024)."),
           ("Sacarosa juvenil", ROJO, "en los primeros 15 días consumen 15% menos de agua, aunque no alcanzó significancia (p = 0,051)."),
           ("Adultos", None, "sin diferencias respecto de los controles en todo el período posterior al tratamiento.")),
          "Consumo de agua como porcentaje del control de la misma edad (línea azul = 100%). ANOVA de medidas repetidas, interacción edad × tratamiento × tiempo: F(9,46; 170,30) = 7,52; p < 0,0001.",
          ley=None, n="n = 7 cajas por grupo", notas_orador="La línea azul es el control, 100%. Líneas punteadas: juveniles. Líneas llenas: adultos. Primera señal de que la "
          "exposición juvenil deja algo que la adulta no.")

# ============================================================ 4. open field
s = base(OF + [(" (OF): prueba de campo abierto", {})], "Permite evaluar la conducta de tipo ansioso y la locomoción.",
         "Open field", "En una arena abierta, el animal tiende a quedarse cerca de las paredes; explorar el centro indica menos conducta de tipo ansioso. "
         "Arena de 75 por 75 centímetros, 5 minutos por animal. El piso se divide en tres zonas concéntricas. En cada zona se miden "
         "las entradas, el tiempo y la distancia recorrida.")
figura(s, "of_zonas", 0.7, 2.2, 5.8, 4.4)
apuntes(s, (("Fundamento", None, "se basa en el conflicto natural entre la aversión innata de los roedores a los espacios abiertos y su "
             "impulso por explorar un entorno nuevo."),
            ("La prueba", None, "arena de 75 × 75 cm; 5 minutos por animal."),
            ("Tres zonas", None, "1 central, 2 intermedia y 3 periférica."),
            ("Qué se midió", None, "número de entradas, tiempo y distancia recorrida en cada zona.")), x=7.0, y=1.9, w=5.6, sep=8)
linea(s, 7.0, 5.8, 9.5, 5.8)
texto(s, 7.0, 5.92, 5.63, 0.9, [("Más centro  →  ", {"negrita": True}), ("menor conducta de tipo ansioso\n", {}),
                                ("Más periferia  →  ", {"negrita": True}), ("mayor conducta de tipo ansioso", {})], 18, interlinea=1.15, tras=2)

s = base("ANY-maze tracking software (Stoelting Co., USA)", "Análisis automatizado: el software sigue la posición del animal a lo largo de la prueba.",
         "Open field",
         "Análisis automatizado: el software realiza un seguimiento de la posición del animal a lo largo de la prueba, permitiendo cuantificar "
         "la distancia recorrida, el número de entradas, la distancia recorrida y el tiempo en cada zona. El registro manual a ciegas de la "
         "exploración de objetos se cuenta en el NOR.", tam_titulo=32)
texto(s, 0.7, 3.15, 1.45, 0.9, "Video de\nla prueba", 20, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05, mayus=False)
linea(s, 2.0, 3.6, 2.3, 3.6, color=GRIS, grosor=1.25, flecha=True)
figura(s, "anymaze_of_seguimiento", 2.4, 1.9, 3.4, 3.4)
linea(s, 5.9, 3.6, 6.2, 3.6, color=GRIS, grosor=1.25, flecha=True)
figura(s, "anymaze_of_recorrido", 6.3, 1.9, 3.4, 3.4)
linea(s, 9.8, 3.6, 10.1, 3.6, color=GRIS, grosor=1.25, flecha=True)
texto(s, 10.15, 2.4, 2.55, 2.4, "Distancia recorrida\nEntradas a cada zona\nDistancia en cada zona\nTiempo en cada zona", 18, fuente=SERIF,
      ancla=MSO_ANCHOR.MIDDLE, interlinea=1.15)
texto(s, 2.4, 5.4, 3.4, 0.4, "Seguimiento del animal", 15, color=GRIS, alin=PP_ALIGN.CENTER, mayus=False)
texto(s, 6.3, 5.4, 3.4, 0.4, "Recorrido", 15, color=GRIS, alin=PP_ALIGN.CENTER, mayus=False)
texto(s, 0.7, 6.78, 11.9, 0.3, "Imágenes: ANY-maze, Stoelting Co. Reproducidas con autorización.", 12, color=GRIS)

# cuatro gráficos (Sol sacó la zona 1 sola) en dos diapositivas de dos, con el resultado de cada uno escrito debajo (ayuda de memoria)
ST, SA = {"negrita": True, "color": VERDE}, {"negrita": True, "color": ROJO}
PANELES = ((("of_dist_total", "Distancia total", [("Igual en los seis grupos\n", {"negrita": True}), ("tratamiento: p = 0,41; edad: p = 0,58", {})]),
            ("of_zonas_visitadas", "Zonas visitadas", [("Stevia ↑ ", ST), ("en las dos edades (p < 0,0001)\n", {}),
                                                      ("Sacarosa juvenil ↓ ", SA), ("(p < 0,05)", {})])),
           (("of_entradas12", "Entradas a las zonas 1+2", [("Stevia ↑ ", ST), ("en las dos edades (p < 0,0001)\n", {}),
                                                         ("Sacarosa juvenil ↓ ", SA), ("(p < 0,01)", {})]),
            ("of_dist12", "Distancia en las zonas 1+2", [("Stevia ↑ ", ST), ("en las dos edades (p < 0,01)\n", {}),
                                                         ("Sacarosa juvenil ↓ ", SA), ("(p < 0,001)", {})])))
for d, (titulo, idea, notas) in enumerate((
        (": locomoción y zonas visitadas", "La locomoción no cambia. La stevia recorre más zonas de la arena; la sacarosa juvenil, menos.",
         "Panel A: distancia total, igual en los seis grupos (tratamiento p = 0,41; edad p = 0,58), así que lo que sigue no es locomoción. "
         "Panel B: zonas visitadas; la stevia visita más zonas en las dos edades y la sacarosa juvenil, menos."),
        (": zonas centrales", "La stevia explora más las zonas centrales; la sacarosa juvenil, menos.",
         "Paneles C y D, zonas 1+2: entradas y distancia. La stevia sube en las dos edades (control vs. stevia p < 0,0001 en entradas); "
         "la sacarosa baja solo en juveniles."))):
    s = base(OF + [(titulo, {})], idea, "Open field", notas, ancho=7.45, tam_titulo=28, tam_idea=19)
    leyenda(s, 8.35, 0.62)
    ene(s, "n = 7–17 por grupo")
    texto(s, 8.35, 1.36, 4.28, 0.3, "Más centro = menor conducta de tipo ansioso", 14, color=GRIS)
    for k, (f, tt, res) in enumerate(PANELES[d]):
        x = 1.2 + k * 5.7
        texto(s, x, 2.15, 5.2, 0.3, [(chr(65 + 2 * d + k) + "  ", {"negrita": True}), (tt, {})], 17)
        figura(s, f, x, 2.55, 5.2, 3.0)
        texto(s, x, 5.65, 5.2, 0.7, res, 16, interlinea=1.12, mayus=False)
    pie(s, "ANOVA de dos vías; Tukey: * p < 0,05; ** p < 0,01; *** p < 0,001; **** p < 0,0001. Media ± SEM.")

s = base(OF + [(": ", {}), ("rearing", {"cursiva": True})], "Exploración vertical: la rata se para sobre las patas traseras para explorar el entorno.", "Open field",
         "El rearing es una conducta exploratoria: el animal se para en dos patas para explorar el ambiente. Menos rearing indica menor exploración "
         "vertical. En juveniles lo redujeron los dos endulzantes; en adultos, solo la stevia.")
leyenda(s, 8.35, 0.62)
ene(s, "n = 7–17 por grupo")
for k, (f, t) in enumerate((("of_rearing_n", "número de eventos"), ("of_rearing_t", "tiempo"))):
    x = 0.7 + k * 3.85
    texto(s, x, 2.15, 3.7, 0.35, [(chr(65 + k) + "  ", {"negrita": True}), ("Rearing", {"cursiva": True}), (": " + t, {})], 17)
    figura(s, f, x, 2.55, 3.7, 3.75)
figura(s, "of_rearing_dib", 8.55, 1.95, 1.7, 1.4)
apuntes(s, (("Qué indica", None, "conducta exploratoria, registrada a mano sin conocer el grupo: menos rearing, menor exploración vertical."),
            ("Juveniles", None, "lo redujeron los dos endulzantes (p < 0,0001)."),
            ("Adultos", VERDE, "solo la stevia (tiempo: p < 0,05).")), x=8.55, y=3.45, w=4.08, tam=15, sep=6)
pie(s, "ANOVA de dos vías. Número: interacción edad × tratamiento F(2, 73) = 6,67; p = 0,0022. Tiempo: diferencias por tratamiento "
       "F(2, 72) = 8,81; p = 0,0004. Media ± SEM.")

s = base(OF + [(": conclusiones", {})], "", "Open field",
         "Cierre del open field: la stevia, perfil de tipo ansiolítico en las dos edades; la sacarosa juvenil, ansiogénico. Transición: cambió la "
         "conducta de tipo ansioso; ¿y la memoria?")
eje_fichas(s, (("Zonas centrales", "conducta de tipo ansioso"), ("Rearing", "exploración vertical")), "",
           ((("↑", "Stevia juvenil y adulto", VERDE, "entradas: p < 0,0001; distancia: p < 0,01"),
             ("↓", "Sacarosa juvenil", ROJO, "entradas: p < 0,01; distancia: p < 0,001")),
            (("↓", "Stevia juvenil y adulto", VERDE, "tiempo: p < 0,01 (juvenil) y p < 0,05 (adulto)"),
             ("↓", "Sacarosa juvenil", ROJO, "número: p < 0,0001; tiempo: p < 0,05"))),
           bandas=(("=", "Sacarosa adulto", ROJO, ": sin diferencias con su control"),),
           veredicto="Stevia: efecto de tipo ansiolítico a largo plazo, en las dos edades. Sacarosa juvenil: efecto de tipo ansiogénico a largo plazo.")
pie(s, "↑ ↓ Respecto del control de su edad (Tukey). La distancia total no cambió entre los grupos (p = 0,41).")

# ==================================================================== 5. NOR
s = base("Reconocimiento de objeto novedoso (NOR)", [("Novel Object Recognition", {"cursiva": True}), (". Permite evaluar la memoria episódica.", {})], "NOR",
         "La prueba se basa en la tendencia espontánea de los roedores a explorar la novedad. Habituación de 3 días, 5 minutos "
         "por día. Fase de muestreo (T1): dos objetos idénticos. Ensayos de elección: uno de los objetos se reemplaza por uno nuevo, a las 2 horas, a las "
         "24 horas y a los 7 días, con un objeto nuevo distinto cada vez. Decir en voz alta: una tasa de 0,5 indica que explora los dos objetos por "
         "igual, no los distingue; más de 0,5, que prefiere la novedad.", tam_titulo=34)
figura(s, "nor_protocolo", 0.7, 1.9, 6.3, 3.5)
apuntes(s, (("Fundamento", None, "tendencia espontánea de los roedores a explorar la novedad."),
            ("Habituación", None, "3 días, 5 min por día, sin objetos."),
            ("Fase de muestreo (T1)", None, "dos objetos idénticos, 5 min."),
            ("Ensayos de elección (T2, T3 y T4)", None, "un objeto familiar y uno novedoso, 5 min; 2 h, 24 h y 7 días después de T1. "
             "Cada animal hizo los cuatro ensayos, con un objeto novedoso distinto cada vez."),
            ("Análisis manual a ciegas", None, "el tiempo de exploración de cada objeto se registra a mano, sin conocer el grupo: "
             "hocico a 2 cm o menos del objeto, o tocándolo.")),
        x=7.35, y=1.85, w=5.28, tam=14, sep=5)
texto(s, 0.7, 5.8, 2.75, 0.6, "Tasa de exploración  =", 19, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
texto(s, 3.4, 5.55, 3.7, 0.4, "tiempo en el objeto nuevo", 14, fuente=SERIF, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM)
linea(s, 3.42, 6.08, 7.08, 6.08, grosor=1)
texto(s, 3.4, 6.14, 3.7, 0.4, "tiempo en el nuevo + tiempo en el familiar", 14, fuente=SERIF, alin=PP_ALIGN.CENTER)
texto(s, 0.7, 6.6, 6.4, 0.35, "0,5 = no distingue  ·  > 0,5 = reconoce el nuevo", 16, color=GRIS, mayus=False)

resultado("NOR: fase de muestreo", "En T1, el tratamiento no cambió cuánto exploraron los objetos.", "NOR", "nor_t1",
          (("Tratamiento", None, "sin efecto (p = 0,96)."), ("Edad", None, "los juveniles exploraron más que los adultos (p < 0,0001)."),
           ("Control de la prueba", None, "exploran igual → la diferencia posterior es de memoria.")),
          "Barras llenas: objeto izquierdo; rayadas: objeto derecho. ANOVA de tres vías (edad × tratamiento × posición).",
          icono="nor_foto_t1", n="n = 9–10 por grupo",
          notas_orador="En T1 el animal explora dos objetos idénticos, así que no se espera preferencia por ninguno: es la fase en la que adquiere "
          "la memoria de los objetos. Sirve además de control: todos los grupos exploraron lo mismo (tratamiento p = 0,96) y sin efecto de la posición (p = 0,19), de modo que una diferencia en los ensayos de elección refleja la memoria y no cuánto exploró. Los juveniles exploraron más que los adultos.")
for t, iti, titulo, tf, items, pie_t, notas in (
        ("T2", "2 h", "NOR ITI 2 h: memoria a corto plazo", "nor_t2_edad",
         (("Sacarosa juvenil", ROJO, "explora menos el objeto nuevo que su control (p = 0,0017)."), ("Stevia adulto", VERDE, "explora menos el objeto nuevo que su control (p = 0,0003).")),
         "Memoria a corto plazo. ANOVA de dos vías, interacción edad × tratamiento: F(2, 49) = 10,13; p = 0,0002.",
         "Dos horas después de T1. Los juveniles expuestos a sacarosa y los adultos expuestos a stevia tuvieron una tasa menor que la de su control, "
         "lo que indica una alteración de la memoria de reconocimiento a corto plazo."),
        ("T3", "24 h", "NOR ITI 24 h: memoria a largo plazo", "nor_t3_edad",
         (("Sacarosa juvenil", ROJO, "explora menos el objeto nuevo que su control (p = 0,0008)."), ("Stevia juvenil", VERDE, "explora menos el objeto nuevo que su control (p = 0,0005).")),
         "Memoria a largo plazo. ANOVA de dos vías, interacción edad × tratamiento: F(2, 49) = 11,67; p < 0,0001.",
         "Veinticuatro horas después de T1. El consumo juvenil de sacarosa y también el de stevia afectaron la memoria de reconocimiento a largo plazo. "
         "En los adultos no hubo diferencias."),
        ("T4", "7 días", "NOR ITI 7 días: memoria persistente", "nor_t4_edad",
         (("Sacarosa juvenil", ROJO, "explora menos el objeto nuevo que su control (p = 0,0009)."),),
         "Memoria a largo plazo persistente. ANOVA de dos vías, interacción edad × tratamiento: F(2, 49) = 7,82; p = 0,0011.",
         "Siete días después de T1. Solo el consumo juvenil de sacarosa afectó la memoria a largo plazo persistente; la stevia no difirió de su control en ninguna edad.")):
    s = resultado(titulo, "", "NOR", tf, items, pie_t, icono=None, tam_titulo=30, ancho=7.6, notas_orador=notas, n="n = 9–10 por grupo")
    tira_nor(s, t, iti)
s = base("NOR: conclusiones", "", "NOR",
         "Leer de izquierda a derecha, siguiendo el tiempo. Los efectos sobre la memoria de reconocimiento dependieron de la edad de exposición. "
         "Los animales expuestos a sacarosa durante la etapa juvenil presentaron déficits persistentes en la memoria de reconocimiento en todos los "
         "intervalos de retención evaluados. En contraste, la exposición a stevia durante la adultez afectó la memoria a corto plazo, mientras que la "
         "exposición durante la etapa juvenil afectó la memoria a largo plazo. Este es el resultado que impide decir que la stevia es inocua. "
         "Transición: el NOR mide memoria de objetos; la SLR pregunta algo más fino, separar dos lugares parecidos.")
eje_fichas(s, (("2 h", "memoria a corto plazo"), ("24 h", "memoria a largo plazo"), ("7 días", "memoria a largo plazo persistente")), "tiempo desde la fase de muestreo (T1)",
           ((("↓", "Sacarosa juvenil", ROJO, "p = 0,0017"), ("↓", "Stevia adulto", VERDE, "p = 0,0003")),
            (("↓", "Sacarosa juvenil", ROJO, "p = 0,0008"), ("↓", "Stevia juvenil", VERDE, "p = 0,0005")),
            (("↓", "Sacarosa juvenil", ROJO, "p = 0,0009"),)),
           bandas=(("=", "Sacarosa adulto", ROJO, ": sin diferencias con su control en ningún tipo de memoria"),),
           veredicto="Sacarosa juvenil: alteración en todos los tipos de memoria. Stevia: en uno solo, y nunca en la persistente.")
pie(s, "↓ Tasa de exploración menor que la del control de su edad (Tukey).")

# ==================================================================== 6. SLR
s = base("Prueba de reconocimiento espontáneo de posición (SLR)", "Evalúa la separación de patrones espaciales: distinguir dos lugares parecidos, una función del giro dentado.", "SLR",
         "Día 1, fase de muestreo: tres objetos iguales durante 10 minutos. Día 2, 24 horas después: dos objetos, uno en la posición familiar y "
         "otro en una posición nueva. En la d-SLR los objetos están separados: baja demanda cognitiva. En la s-SLR están cerca: alta demanda, más "
         "dependiente de la neurogénesis. Cada animal hizo una sola configuración. Decir en voz alta: un índice de 0 indica que explora las dos "
         "posiciones por igual, no distingue la novedad; mayor que 0, reconoce la novedad.", tam_titulo=31)
figura(s, "slr_esquema_grande", 0.7, 1.95, 11.93, 3.95)
texto(s, 0.7, 6.05, 3.4, 0.6, "Índice de discriminación  =", 19, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
texto(s, 4.15, 5.8, 4.2, 0.4, "T posición nueva − T posición familiar", 16, fuente=SERIF, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM)
linea(s, 4.15, 6.33, 8.3, 6.33, grosor=1)
texto(s, 4.15, 6.39, 4.2, 0.4, "T posición nueva + T posición familiar", 16, fuente=SERIF, alin=PP_ALIGN.CENTER)
texto(s, 8.6, 5.75, 4.03, 1.1, [("0 = no distingue\n> 0 = reconoce el cambio", {"color": GRIS, "tam": 16}),
                               ("\nT: tiempo de exploración", {"color": GRIS, "tam": 14})], 16, ancla=MSO_ANCHOR.MIDDLE, mayus=False)

resultado("SLR: fase de muestreo", "El día 1, los grupos con endulzantes no exploraron menos que los controles.", "SLR", "slr_dia1_explor_todos",
          # Thiago, 15 dic. 2026: como en las demás diapositivas de resultados, los grupos que difirieron de su control, en color.
          (("Sacarosa juvenil", ROJO, "exploró más que su control (p = 0,0003)."),
           ("Stevia adulto", VERDE, "exploró más que su control (p = 0,003)."),
           ("Control de la prueba", None, "exploran igual o más → la diferencia posterior es de memoria.")),
          "Tiempo total de exploración de los tres objetos el día 1; la fase de muestreo es la misma en la d-SLR y en la s-SLR. ANOVA de dos vías, "
          "interacción edad × tratamiento: F(2, 111) = 7,78; p = 0,0007. Media ± SEM.",
          caja_fig=(1.2, 2.1, 6.3, 4.1), n="n = 18–20 por grupo", icono="icono_slr_ambas",
          notas_orador="La fase de muestreo es la misma para las dos tareas, así que se muestran todos los animales juntos. Ningún grupo con endulzantes "
          "exploró menos que su control: los grupos sacarosa juvenil y stevia adulto exploraron incluso más. Por eso, si después discriminan peor, no es por "
          "haber explorado menos los objetos el día 1. (La distancia recorrida el día 1 no se muestra: su diferencia entre grupos se explica sobre todo "
          "por la cohorte, porque los animales de 2026 recorrieron más que los de 2025 y los controles son todos de cohortes anteriores.)")
resultado("d-SLR: objetos separados", "Con baja demanda cognitiva, solo la sacarosa consumida en la etapa juvenil alteró la discriminación.", "SLR", "slr_di_d",
          (("Sacarosa juvenil", ROJO, "DI menor que el de su control (p = 0,009)."), ("Adultos", None, "sin diferencias entre tratamientos."),
           ("Stevia", VERDE, "igual que el control (juvenil: p = 0,87).")),
          "ANOVA de dos vías, diferencias por tratamiento: F(2, 52) = 4,58; p = 0,015.", foco=(1,), n="n = 9–10 por grupo", icono="icono_dslr")
resultado("s-SLR: objetos cercanos", "Cuando la demanda cognitiva es mayor, el grupo sacarosa no logró discriminar la posición novedosa.", "SLR", "slr_di_s",
          (("Sacarosa juvenil", ROJO, "DI menor que el de su control (p = 0,041)."), ("Sacarosa adulto", ROJO, "DI menor que el de su control (p = 0,032)."),
           ("Stevia", VERDE, "sin diferencias con su control (juvenil: p = 0,97; adulto: p = 0,29).")),
          "ANOVA de dos vías, diferencias por tratamiento: F(2, 53) = 6,67; p = 0,003.", foco=(1, 4), n="n = 9–10 por grupo", icono="icono_sslr")
s = base("SLR: conclusiones", "", "SLR",
         "Leer de izquierda a derecha, de menor a mayor demanda cognitiva. Sacarosa: la exposición durante la etapa juvenil afecta la memoria espacial "
         "tanto en condiciones de baja como de alta demanda cognitiva, mientras que la exposición durante la adultez compromete el desempeño únicamente "
         "en condiciones de alta demanda cognitiva. Stevia: no se detectan alteraciones significativas en la capacidad de discriminación espacial, "
         "independientemente de la edad de exposición y de la demanda cognitiva de la tarea. A diferencia de la sacarosa, la exposición a stevia no "
         "produce alteraciones significativas a largo plazo en la capacidad de separación de patrones espaciales, una función cognitiva estrechamente "
         "vinculada con la plasticidad del giro dentado. "
         "Cierre oral: considerando la participación de la neurogénesis hipocampal en la separación de patrones espaciales, nos propusimos "
         "investigar si los efectos conductuales observados se acompañan de modificaciones en la proliferación celular y en la población de "
         "neuronas inmaduras del giro dentado.")
eje_fichas(s, (("d-SLR", "objetos separados: baja demanda cognitiva"), ("s-SLR", "objetos cercanos: alta demanda cognitiva")), "demanda cognitiva",
           ((("↓", "Sacarosa juvenil", ROJO, "p = 0,009"),),
            (("↓", "Sacarosa juvenil", ROJO, "p = 0,041"), ("↓", "Sacarosa adulto", ROJO, "p = 0,032"))),
           bandas=(("=", "Stevia", VERDE, ": sin diferencias con su control, en las dos edades y en las dos tareas"),),
           veredicto="A diferencia de la sacarosa, la exposición a stevia no altera a largo plazo la separación de patrones espaciales.")
pie(s, "↓ Índice de discriminación menor que el del control de su edad (Tukey).")

# =========================================================== 7. neurogénesis
s = base("Neurogénesis en el giro dentado (GD) hipocampal", "Puerta de entrada del hipocampo: ahí nacen neuronas nuevas durante toda la vida.", "Neurogénesis",
         "Primero, qué es la neurogénesis: en el GD se generan neuronas nuevas a lo largo de la vida. Las células madre de la zona subgranular "
         "proliferan, se diferencian en neuronas inmaduras y maduran hasta integrarse al circuito. PCNA y Ki67 marcan las células en proliferación; "
         "DCX, las neuronas inmaduras. Después, el antecedente: el efecto de la sacarosa. Y por último la pregunta de esta etapa: qué sucede con "
         "la stevia. Con la stevia, la proliferación se midió con Ki67, porque el anticuerpo de PCNA se venció y el único que funcionó fue uno de Ki67.",
         tam_titulo=34)
figura(s, "gd_neurogenesis_sol", 0.7, 1.8, 11.93, 3.75)
texto(s, 0.7, 5.65, 11.93, 0.9, [("Neurogénesis: ", {"negrita": True}),
                                 ("generación de neuronas nuevas a partir de células progenitoras. En el hipocampo adulto ocurre en la zona subgranular "
                                  "del GD: las células proliferan, se diferencian en neuronas inmaduras y maduran hasta integrarse al circuito.", {})],
      18, interlinea=1.1)
s = base("Cuantificación de células positivas para PCNA y/o DCX", "", "Neurogénesis",
         "Cortes coronales del hipocampo dorsal, marcados con anticuerpos contra PCNA y DCX y observados en un microscopio confocal. "
         "Se toman 5 cortes por animal, uno de cada cuatro cortes seriados de 70 µm, es decir, separados por 280 µm: así se recorre el hipocampo "
         "dorsal sin contar dos veces la misma célula. En Fiji se delimita el área de cada labio y se cuentan las células "
         "positivas. El resultado se expresa en células por milímetro cuadrado.", tam_titulo=32)
for k, (f, t) in enumerate((("gd_pcna", "Células proliferativas (Ki67)"), ("gd_dcx", "Neuronas inmaduras (DCX)"))):
    x = 0.7 + k * 3.6
    figura(s, f, x, 1.6, 3.4, 3.4)
    texto(s, x, 5.08, 3.4, 0.4, [(t, {"negrita": True})], 15, interlinea=1.05)
texto(s, 0.7, 5.55, 7.0, 0.7, "El mismo campo del giro dentado en cada canal. Imagen ilustrativa.", 14, color=GRIS, interlinea=1.1)
apuntes(s, (("Área DCX+", None, "qué porcentaje de la capa granular está ocupado por la marca de DCX. Se mide sin la SGZ, donde están los "
            "cuerpos de estas neuronas: así el área refleja sus prolongaciones y las neuronas que migran hacia la capa granular."),),
        x=0.7, y=5.95, w=7.0, tam=14, sep=4)
apuntes(s, (("Tejido", None, "cortes coronales de 70 µm del hipocampo dorsal; 5 por animal, separados por 280 µm."),
            ("Marcación", None, "anticuerpos contra PCNA o Ki67 (verde) y DCX (rojo); núcleos con DAPI."),
            ("Imágenes", None, "microscopio confocal de disco giratorio (Olympus IX81-DSU), con los mismos parámetros de adquisición en todas "
             "las muestras."),
            ("Recuento en Fiji", None, "se cuantificaron células positivas dentro de un área delimitada que comprendía la zona subgranular (SGZ) del GD. "
             "Las imágenes se analizaron y cuantificaron mediante el software Fiji (ImageJ v1.54; Schindelin et al., 2012). Resultado: células por mm²."),
            ), x=7.95, y=1.6, w=4.68, tam=14, sep=7)

s = base("Inmunofluorescencia", "PCNA en verde y DCX en rojo, en el giro dentado.", "Neurogénesis", "Las flechas marcan células con las dos marcas.")
from PIL import Image as _Im
_iw, _ih = _Im.open(os.path.join(IMG, "ihc_fotos_grande.png")).size
_h = 4.55; _w = _iw * _h / _ih; _x = 1.25; _y = 2.15
s.shapes.add_picture(os.path.join(IMG, "ihc_fotos_grande.png"), Inches(_x), Inches(_y), height=Inches(_h))
for i, t in enumerate(("Control juvenil", "Sacarosa juvenil", "Control adulto", "Sacarosa adulto")):
    texto(s, _x + i * _w / 4, _y - 0.4, _w / 4, 0.35, [(t, {"negrita": True})], 16, alin=PP_ALIGN.CENTER, mayus=False)
for j, t in enumerate(("PCNA", "DCX")):
    texto(s, 0.55, _y + j * _h / 2 + _h / 4 - 0.2, 0.65, 0.4, [(t, {"negrita": True})], 16, alin=PP_ALIGN.CENTER, mayus=False)
apuntes(s, (("Flechas", None, "células PCNA+ / DCX+."), ("Círculos", None, "ampliación de la zona marcada."),
            ("Escala", None, "barra de 100 µm; objetivo de 20×.")), x=_x + _w + 0.3, y=2.2, w=12.63 - (_x + _w + 0.3))
L2 = ((AZUL, "Control"), (ROJO, "Sacarosa"))

s = base("Neurogénesis: control y sacarosa", "Resultados previos demostraron que el consumo de sacarosa reduce la proliferación celular y el número de "
         "neuroblastos en proliferación, sin modificar el número total de células DCX+.",
         "Neurogénesis", "Presentarlo como antecedente: resultados previos demostraron que el consumo de sacarosa reduce la neurogénesis. A: PCNA, menos "
         "células en proliferación con sacarosa en las dos edades (p = 0,0004 en ambas). B: doble marca, menos neuroblastos en proliferación (juvenil "
         "p < 0,0001; adulto p = 0,0005): el mismo patrón que el déficit en la s-SLR, en las dos edades. C: DCX, sin efectos (tratamiento p = 0,33).")
# Thiago, 15 dic. 2026: punteo de resultados a la derecha, como en la diapositiva de la stevia.
leyenda(s, 8.2, 2.1, L2)
linea(s, 8.2, 2.58, 12.63, 2.58, color=CLARO)
ene(s, "n = 5 animales por grupo", 8.2, 2.74)
for k, (f, t) in enumerate((("ihc_pcna_sinY", "PCNA+"), ("ihc_pcna_dcx_sinY", "PCNA+ / DCX+"), ("ihc_dcx_sinY", "DCX+"))):
    x = 0.7 + k * 2.5
    texto(s, x, 2.1, 2.45, 0.4, [(chr(65 + k) + "  ", {"negrita": True}), (t, {})], 17)
    figura(s, f, x, 2.6, 2.4, 3.6)
apuntes(s, (("Sacarosa juvenil", ROJO, "menos células PCNA+ (p = 0,0004) y PCNA+/DCX+ (p < 0,0001) que su control."),
            ("Sacarosa adulto", ROJO, "menos células PCNA+ (p = 0,0004) y PCNA+/DCX+ (p = 0,0005) que su control."),
            ("DCX+ (C)", None, "sin diferencias en ninguna edad (p = 0,33).")), y=3.15, tam=15, sep=8)
pie(s, "ANOVA de dos vías, diferencia por tratamiento. Media ± SEM; 5 secciones por animal.")

L_ST = ((AZUL, "Control"), (VERDE, "Stevia"))
s = base("Neurogénesis: control y stevia", "La stevia juvenil no cambia la proliferación, pero aumenta las neuronas inmaduras (DCX+).",
         "Neurogénesis", "En esta etapa quisimos saber qué sucede con la stevia. Se promediaron las 5 secciones de cada animal. La proliferación se midió "
         "con Ki67. Hay un solo grupo control, por eso es un ANOVA de una vía con tres grupos, y no de dos vías como con la sacarosa. "
         "A: Ki67, sin diferencias. B: DCX, la stevia juvenil tiene más células DCX+ que el control y que el grupo stevia adulto; el grupo adulto, igual al control.")
leyenda(s, 8.2, 2.1, L_ST)
linea(s, 8.2, 2.58, 12.63, 2.58, color=CLARO)
ene(s, "n = 6–7 animales por grupo", 8.2, 2.74)
for k, (f, t) in enumerate((("ihc_stevia4_ki67", "Ki67+: proliferación"), ("ihc_stevia4_dcx", "DCX+: neuronas inmaduras"))):
    x = 0.7 + k * 3.75
    texto(s, x, 2.1, 3.6, 0.4, [(chr(65 + k) + "  ", {"negrita": True}), (t, {})], 17)
    figura(s, f, x, 2.6, 3.6, 3.75)
apuntes(s, (("Stevia juvenil", VERDE, "más neuronas inmaduras (DCX+) que su control (p = 0,002)."),
            ("Stevia adulto", None, "sin diferencias con su control."),
            ("Proliferación (Ki67+)", None, "sin diferencias entre los grupos (p = 0,39).")), y=3.15, tam=15, sep=8)
pie(s, "ANOVA de una vía y Tukey. Ki67: F(2, 17) = 0,99; p = 0,39. DCX: F(2, 17) = 12,90; p = 0,0004. Media ± SEM; 5 secciones por animal.")

s = base("Neurogénesis: control y stevia (2)", "En la stevia juvenil, la marca de DCX ocupa más área de la capa granular.",
         "Neurogénesis", "C: el porcentaje del área de la capa granular ocupado por la marca de DCX, otra forma de medir lo mismo sin contar células: "
         "mayor en la stevia juvenil. Se midió en la capa granular, sin la zona subgranular donde están los somas, así que refleja más prolongaciones "
         "y más neuronas que migran hacia la capa granular: esas neuronas inmaduras están madurando y serían funcionales. D: células Ki67+/DCX+ en la "
         "zona subgranular, los neuroblastos que todavía se dividen: sin diferencias; son muy pocas células, así que esta medida tiene poca potencia. "
         "Es lo contrario de la sacarosa: la sacarosa bajó la proliferación y los neuroblastos en división; la stevia no los cambió, pero dejó más "
         "neuronas inmaduras. Eso sugiere un efecto en etapas posteriores a la proliferación: diferenciación, supervivencia o maduración.")
leyenda(s, 8.2, 2.1, L_ST)
linea(s, 8.2, 2.58, 12.63, 2.58, color=CLARO)
ene(s, "n = 6–7 animales por grupo", 8.2, 2.74)
for k, (f, t) in enumerate((("ihc_stevia4_area", "Área DCX+ en la capa granular"), ("ihc_stevia4_dobles", "Ki67+ / DCX+ en la SGZ"))):
    x = 0.7 + k * 3.75
    texto(s, x, 2.1, 3.6, 0.4, [(chr(67 + k) + "  ", {"negrita": True}), (t, {})], 17)
    figura(s, f, x, 2.6, 3.6, 3.75)
apuntes(s, (("Stevia juvenil", VERDE, "la marca de DCX ocupa más área de la capa granular que en su control (p = 0,004)."),
            ("Stevia adulto", None, "sin diferencias con su control."),
            ("Ki67+ / DCX+ (D)", None, "sin diferencias entre los grupos (p = 0,38)."),
            ("Qué sugiere", None, "esas neuronas inmaduras estarían madurando y serían funcionales; la stevia actuaría en etapas "
             "posteriores a la proliferación.")), y=3.15, tam=15, sep=6)
pie(s, "ANOVA de una vía y Tukey. Media ± SEM; 5 secciones por animal. Área medida sin la SGZ.")

s = base("Neurogénesis hipocampal: conclusiones", "", "Neurogénesis",
         "Leer de izquierda a derecha, siguiendo las etapas de la neurogénesis. Texto de la Dra. Kruse: "
         "1. La exposición a sacarosa, tanto durante la etapa juvenil como adulta, disminuye de manera persistente la proliferación celular y el número "
         "de neuroblastos en proliferación, sin modificar la población total de células DCX+. "
         "2. La exposición juvenil a stevia incrementa el número de neuroblastos y neuronas inmaduras (DCX+), así como sus prolongaciones y las "
         "neuronas migratorias en la capa granular, lo que sugiere que están madurando y son funcionales, sin modificar la proliferación celular. "
         "3. Ambos endulzantes modulan diferencialmente la neurogénesis hipocampal: mientras que la sacarosa afecta etapas proliferativas, la stevia "
         "podría modular etapas posteriores, asociadas con la diferenciación, maduración y/o supervivencia neuronal. "
         "4. La etapa juvenil podría constituir una ventana de particular susceptibilidad a los efectos de la stevia sobre la plasticidad hipocampal. "
         "Transición: hasta acá, cada medida por separado; ahora, todas juntas.", tam_titulo=34)
eje_fichas(s, (("Proliferación celular", "PCNA+ o Ki67+"), ("Neuroblastos en proliferación", "PCNA+ / DCX+ o Ki67+ / DCX+"),
               ("Neuronas inmaduras", "DCX+, prolongaciones y migración")),
           "etapas de la neurogénesis",
           ((("↓", "Sacarosa", ROJO, "juvenil y adulto: p = 0,0004"), ("=", "Stevia", VERDE, "sin diferencias (p = 0,39)")),
            (("↓", "Sacarosa", ROJO, "juvenil y adulto: p ≤ 0,0005"), ("=", "Stevia", VERDE, "sin diferencias (p = 0,38)")),
            (("↑", "Stevia juvenil", VERDE, "DCX+: p = 0,002; área: p = 0,004"), ("=", "Stevia adulto", VERDE, "sin diferencias (p = 0,80)"),
             ("=", "Sacarosa", ROJO, "sin diferencias (p = 0,33)"))),
           veredicto="Mientras que la sacarosa afecta etapas proliferativas, la stevia podría modular etapas posteriores: diferenciación, "
                     "maduración y/o supervivencia neuronal.",
           yv=5.62)
# Thiago, 15 dic. 2026: la relación con la separación de patrones, a la vista.
texto(s, 0.7, 4.62, 7.35, 0.85, [("Y en la conducta: ", {"negrita": True}),
                                ("la sacarosa también alteró la separación de patrones (s‑SLR) en las dos edades; la stevia no la alteró.", {})],
      17, interlinea=1.1, mayus=False)

# =========================================================== 8. multivariado
s = base("Análisis multivariado", "¿Es posible identificar el grupo experimental al que pertenece cada animal a partir de su perfil neurobiológico?", "Multivariado",
         "Este es el aporte de bioingeniería. Se hizo con la SLR, que es la prueba con todas las medidas de cada animal: 117 animales y 5 medidas. "
         "PCA: junta las medidas que varían juntas en pocos ejes. Clustering: arma grupos por parecido, sin saber el tratamiento. "
         "Random Forest: aprende con unos animales y adivina el grupo de otros que nunca vio; si acierta más que el azar, las medidas llevan información del tratamiento.")
texto(s, 0.7, 2.05, 11.9, 0.5, "117 animales  ×  5 medidas de la SLR", 26, fuente=SERIF)
texto(s, 0.7, 2.6, 11.9, 0.4, "Exploración de A1, A2 y A3 el día 1, exploración total el día 2 e índice de discriminación.", 16, color=GRIS)
for i in range(3):
    figura(s, "metodos_ml_%d" % (i + 1), 0.7 + i * 4.05, 3.1, 3.95, 2.2)
for i, it in enumerate((("PCA: resume", None, "¿En cuántas dimensiones se resumen las cinco medidas?"),
                        ("Clustering: agrupa a ciegas", None, "¿Los animales se agrupan solos según su tratamiento?"),
                        ("Random Forest: aprende y predice", None, "¿Se puede predecir el grupo de un animal que el modelo no vio?"))):
    apuntes(s, (it,), x=0.7 + i * 4.05, y=5.35, w=3.95, tam=16)

resultado("PCA: dos dimensiones", "La exploración y la discriminación son independientes: discriminar peor no se explica por explorar menos.", "Multivariado", "ml_receta",
          (("Eje 1: cuánto explora", None, "reúne las cuatro medidas de exploración (49,7% de la variación)."),
           ("Eje 2: cuánto discrimina", None, "es el índice de discriminación (19,6%)."),
           ("Son independientes", None, "explorar más no implica discriminar mejor.")),
          "Análisis de componentes principales sobre las 5 medidas estandarizadas. El grosor de cada línea indica cuánto pesa la medida en su eje.",
          ley=None, caja_fig=(0.7, 2.1, 7.2, 4.1), n="n = 18–20 por grupo (d-SLR + s-SLR)",
          notas_orador="El PCA busca qué medidas varían juntas. Las cuatro medidas de exploración van juntas y forman el eje 1: cuánto explora el animal. "
          "El índice de discriminación va por su cuenta y forma el eje 2: cuánto discrimina. Entre los dos resumen el 69% de la variación. Y son "
          "independientes: un animal que explora mucho no necesariamente discrimina mejor.")
resultado("PCA: dónde queda cada grupo", "La sacarosa queda en la zona de los que discriminan menos; la stevia, con los controles.", "Multivariado", "ml_mapa",
          (("Sacarosa", ROJO, "abajo, en las dos edades: discrimina menos (eje 2, p = 0,0024)."),
           ("Stevia", VERDE, "arriba, con los controles. El grupo adulto se corre a la derecha: explora más, pero discrimina igual.")),
          "Media ± SEM de cada grupo en los dos ejes. ANOVA de dos vías sobre cada eje; sin diferencias entre cohortes (eje 1: p = 0,37; eje 2: p = 0,32).",
          caja_fig=(0.7, 2.1, 7.2, 4.1), n="n = 18–20 por grupo",
          notas_orador="Cada símbolo es la media de un grupo: círculos, juveniles; triángulos, adultos. Arriba, en verde, los que discriminan; abajo, "
          "en rojo, los que discriminan menos. Los dos grupos sacarosa quedan abajo, en las dos edades. La stevia queda arriba, con los controles: "
          "el grupo adulto explora más, pero discrimina igual que el control. El clustering, en cambio, no separa a los animales por tratamiento: los efectos son sutiles (diapositiva de respaldo).")
resultado("Random Forest", "Un clasificador reconoce el grupo por encima del azar, y la medida que más pesa es el DI.", "Multivariado", "ml_rf_aciertos",
          (("Seis grupos", None, "exactitud de 0,30; el azar es 0,17 (p = 0,006)."),
           ("Con perfil reconocible", None, "sacarosa juvenil (54%) y control juvenil (50%)."),
           ("Sin perfil propio", VERDE, "stevia juvenil (6%): se reparte entre los demás grupos.")),
          "A: animales de cada grupo bien clasificados; línea punteada: azar. B: importancia de cada medida. Validación cruzada de 5 particiones × 10.",
          caja_fig=(0.7, 2.2, 7.3, 4.0), n="n = 18–20 por grupo (d-SLR + s-SLR)",
          notas_orador="Panel A: de cada grupo, qué porcentaje de los animales reconoció el modelo. La línea punteada es el azar: con seis grupos, 17%. "
          "La sacarosa juvenil y el control juvenil se reconocen bien, la mitad de las veces; la stevia juvenil casi nunca, porque no tiene un perfil "
          "propio y se reparte entre los demás grupos. Panel B: la medida que más pesa es el índice de discriminación. En conjunto, la exactitud es "
          "de 0,30 contra 0,17 del azar, y la prueba de permutación confirma que no es casualidad (p = 0,006).")
# ================================================================ conclusiones finales
# Texto de Sol (14 dic. 2026): reemplaza a las cuatro diapositivas de discusión. La última frase del tercer punto se dice, no se escribe.
s = base("Conclusiones finales", "", "Conclusiones", "Decir, sin que esté escrito: ambos endulzantes modularían distintas etapas de la neurogénesis hipocampal.")
# Thiago, 15 dic. 2026: el texto de Sol, resumido con el formato de títulos; el texto completo se dice (guion).
FINALES = (("La stevia tiene un efecto de tipo ansiolítico a largo plazo",
            "En las dos edades de exposición. La sacarosa juvenil, en cambio, tiene un efecto de tipo ansiogénico."),
           ("Las alteraciones de la memoria de reconocimiento por stevia son acotadas",
            "Dependen de la edad y del intervalo, y no afectan la memoria a largo plazo persistente. La sacarosa juvenil altera todos los tipos de memoria."),
           ("La sacarosa y la stevia actúan sobre etapas distintas de la neurogénesis",
            "Sacarosa: ↓ proliferación y peor separación de patrones con alta demanda, en las dos edades. "
            "Stevia juvenil: ↑ neuronas inmaduras, sin alterar la separación de patrones."),
           ("La etapa juvenil es una ventana de particular susceptibilidad",
            "Cambios persistentes en el consumo de agua, alteraciones más amplias con sacarosa y cambios en la neuroplasticidad con stevia."))
for k, (a, b) in enumerate(FINALES):
    y = 1.5 + k * 1.3
    texto(s, 0.7, y - 0.05, 0.6, 0.6, str(k + 1), 30, fuente=SERIF, color=GRIS)
    texto(s, 1.4, y, 11.2, 1.2, [(a + "\n", {"fuente": SERIF, "tam": 24}), (b, {"tam": 17, "color": GRIS})], 24, interlinea=1.05, tras=2)
    if k:
        linea(s, 0.7, y - 0.12, 12.63, y - 0.12, color=CLARO)

s = base("En síntesis", "La stevia no reproduce la mayoría de las alteraciones neurobiológicas inducidas por sacarosa; sin embargo, su consumo no es inocuo.", "Conclusiones",
         "Bueno, acá les dejo la síntesis de los resultados. Muchas gracias por su atención. ¿Alguna pregunta? Dejar esta diapositiva en pantalla durante las preguntas.", tam_idea=20)
for j, (t, c) in enumerate((("Stevia", VERDE), ("Sacarosa", ROJO))):
    texto(s, 4.3 + j * 4.25, 1.95, 4.0, 0.5, [(t, {"negrita": True})], 24, color=c)
linea(s, 0.7, 2.45, 12.63, 2.45, grosor=1)
# Textos de las celdas: Sol, 9 dic. 2026 (se habla de grupos: "adulto", no "adulta").
for i, (a, b, c) in enumerate((("Conducta tipo ansiosa", "Efecto ansiolítico en ambos grupos etarios", "Efecto ansiogénico en el grupo juvenil"),
                               ("Memoria de reconocimiento", "Alterada la memoria a corto plazo (adulto) y a largo plazo (juvenil)",
                                "Alterada en todos los tipos de memoria de reconocimiento, solo en el grupo juvenil"),
                               ("Separación de patrones", "Conservada", "Alterada en ambos grupos de edad cuando la demanda cognitiva es alta (s‑SLR)"),
                               ("Neurogénesis", "Más neuronas inmaduras (juvenil); proliferación sin cambios", "Menor proliferación en los dos grupos etarios"))):
    y = 2.5 + i * 0.87
    texto(s, 0.7, y, 3.5, 0.82, a, 21, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
    texto(s, 4.3, y, 4.0, 0.82, b, 16, ancla=MSO_ANCHOR.MIDDLE)
    texto(s, 8.55, y, 4.08, 0.82, c, 16, ancla=MSO_ANCHOR.MIDDLE)
    linea(s, 0.7, y + 0.85, 12.63, y + 0.85, color=CLARO)
texto(s, 0.7, 6.15, 7.5, 0.6, [("Muchas gracias", {"fuente": SERIF, "tam": 30}), ("   ¿Preguntas?", {"tam": 22, "color": GRIS})], 30,
      ancla=MSO_ANCHOR.MIDDLE, mayus=False)
s.shapes.add_picture(os.path.join(IMG, "logo_itba.png"), Inches(10.05), Inches(6.12), height=Inches(0.62))
s.shapes.add_picture(os.path.join(IMG, "logo_ibyme.png"), Inches(11.35), Inches(6.12), height=Inches(0.62))


# ================================================================= respaldo
PRINCIPALES = N[0]
SECCIONES = ["Respaldo"]
s = prs.slides.add_slide(prs.slide_layouts[6])
N[0] += 1
texto(s, 0.9, 2.6, 11, 1.0, "Respaldo", 48, fuente=SERIF)
linea(s, 0.9, 3.85, 3.4, 3.85, grosor=1)
texto(s, 0.9, 4.1, 10.5, 1.0, "Diapositivas que no se presentan: quedan a mano por si las piden en las preguntas.", 20, color=GRIS)

# Thiago, 14 dic. 2026: pasa al respaldo (repetía la de Conclusiones finales).
s = base("Conclusiones", "", "Respaldo",
         "Cinco ideas para llevarse. 1. La exposición a stevia no reproduce la magnitud de las alteraciones a largo plazo inducidas por la sacarosa "
         "sobre el comportamiento de tipo ansioso, la memoria de reconocimiento ni la capacidad de separación de patrones espaciales. 2. Sin embargo, la exposición a stevia produce "
         "modificaciones neurobiológicas persistentes, caracterizadas por un efecto de tipo ansiolítico y alteraciones acotadas de la memoria de "
         "reconocimiento, independientemente de la edad de exposición. 3. La stevia no compromete la separación de patrones espaciales. 5. La etapa juvenil constituye una ventana de particular susceptibilidad a los "
         "efectos de ambos endulzantes, evidenciada por una mayor amplitud de las alteraciones neuroconductuales inducidas por la sacarosa y por el "
         "aumento del número de neuronas inmaduras asociado a la exposición a stevia. Esta mayor susceptibilidad podría estar relacionada, al menos en "
         "parte, con las mayores dosis de endulzantes consumidas por unidad de peso corporal durante la etapa juvenil en condiciones de libre acceso. "
         "4. La sacarosa y la stevia modulan diferencialmente la neurogénesis hipocampal: la sacarosa disminuye la proliferación celular y los "
         "neuroblastos en proliferación, mientras que la exposición juvenil a stevia incrementa las neuronas inmaduras sin modificar la proliferación.")
CONCLUSIONES = (("La stevia no reproduce la magnitud de los efectos de la sacarosa",
                 "Sobre la conducta de tipo ansioso, la memoria de reconocimiento y la separación de patrones espaciales."),
                ("La stevia produce modificaciones neurobiológicas persistentes",
                 "Efecto de tipo ansiolítico y alteraciones acotadas de la memoria de reconocimiento, en las dos edades de exposición."),
                ("La stevia no compromete la capacidad de separación de patrones espaciales",
                 "A diferencia de la sacarosa, la exposición a stevia no altera la discriminación espacial, independientemente de la edad de exposición y "
                 "de la demanda cognitiva de la tarea."),
                ("La sacarosa y la stevia modulan etapas distintas de la neurogénesis",
                 "Sacarosa: ↓ proliferación celular y neuroblastos en proliferación. Stevia juvenil: ↑ neuronas inmaduras, sin cambios en la proliferación."),
                ("La etapa juvenil es una ventana de particular susceptibilidad",
                 "Sacarosa: alteraciones más amplias. Stevia: más neuronas inmaduras. Posible contribución de la mayor dosis por unidad de peso corporal."))
for k, (a, b) in enumerate(CONCLUSIONES):
    y = 1.42 + k * 1.1
    texto(s, 0.7, y - 0.05, 0.6, 0.6, str(k + 1), 30, fuente=SERIF, color=GRIS)
    texto(s, 1.4, y, 11.2, 1.0, [(a + "\n", {"fuente": SERIF, "tam": 22}), (b, {"tam": 16, "color": GRIS})], 22, interlinea=1.05, tras=2)
    if k:
        linea(s, 0.7, y - 0.1, 12.63, y - 0.1, color=CLARO)

s = base("Limitaciones", "", "Respaldo", "Si preguntan por las limitaciones.")
renglones(s, (("Solo machos: falta estudiarlo en hembras.", ""),
              ("No se estudió la expresión de calretinina (CR) y parvalbúmina (PV) a largo plazo.", ""),
              ("El análisis multivariado se hizo solo con la SLR.", "Es la única prueba con todas las medidas de cada animal")),
          y=2.0, paso=1.25, tam=24, tam2=17)

s = base("Resumen de resultados", "Cada grupo tratado, comparado con el control de su edad.", "Respaldo",
         "Leer por filas. El grupo sacarosa juvenil afecta todo. El grupo sacarosa adulto, solo lo que depende de la neurogénesis. La stevia, la conducta "
         "tipo ansiosa y la memoria de reconocimiento, pero no la separación de patrones.")
tabla(s, ("Centro\n(OF)", "Rearing", "NOR\n2 h", "NOR\n24 h", "NOR\n7 días", "d-SLR", "s-SLR", "PCNA /\nKi67", "Doble marca", "DCX+"),
      (("Stevia juvenil", VERDE, ("↑", "↓", "=", "↓", "=", "=", "=", "=", "=", "↑")),
       ("Stevia adulto", VERDE, ("↑", "↓", "↓", "=", "=", "=", "=", "=", "=", "=")),
       ("Sacarosa juvenil", ROJO, ("↓", "↓", "↓", "↓", "↓", "↓", "↓", "↓", "↓", "=")),
       ("Sacarosa adulto", ROJO, ("=", "=", "=", "=", "=", "=", "↓", "↓", "↓", "="))), ancho_rot=2.9, ancho=0.9)
texto(s, 0.7, 6.3, 11.9, 0.4, "↑  Mayor que el control          ↓  Menor          =  Sin diferencias", 19)

s = base("Hipótesis", "Se cumplió solo en parte.", "Respaldo",
         "La seguridad de la stevia como alternativa al azúcar, sobre todo durante el desarrollo, necesita una evaluación más profunda.")
texto(s, 0.7, 2.3, 5.5, 2.6, [("Lo que se cumplió\n", {"tam": 18, "color": GRIS}),
                              ("La stevia no reprodujo los efectos adversos de la sacarosa sobre la memoria a largo plazo persistente, la separación de patrones "
                               "ni la proliferación celular.", {"fuente": SERIF})], 24,
      interlinea=1.18, tras=6)
linea(s, 6.6, 2.35, 6.6, 4.9, color=CLARO)
texto(s, 7.0, 2.3, 5.5, 2.6, [("Lo que no\n", {"tam": 18, "color": GRIS}),
                              ("Sus efectos no fueron neutros: cambió la conducta tipo ansiosa y la memoria de reconocimiento, y en la etapa juvenil "
                               "aumentó las neuronas inmaduras.",
                               {"fuente": SERIF})], 24, interlinea=1.18, tras=6)

s = base("Objetivos: qué se cumplió", "", "Respaldo", "Los de mínima se cumplieron, incluida la neurogénesis del grupo stevia. Los de máxima, sobre la SLR.")
for i, (a, b) in enumerate((("Consumo de las bebidas", "Cumplido"), ("Conducta tipo ansiosa", "Cumplido"), ("Memoria de reconocimiento", "Cumplido"),
                            ("Separación de patrones", "Cumplido"), ("Neurogénesis", "Cumplido"),
                            ("PCA y clustering jerárquico", "Cumplido, sobre la SLR"), ("Random Forest", "Cumplido, sobre la SLR"))):
    y = 1.75 + i * 0.68
    texto(s, 0.7, y, 5.0, 0.5, a, 24, fuente=SERIF)
    texto(s, 5.9, y + 0.05, 6.7, 0.5, b, 20)
    linea(s, 0.7, y + 0.58, 12.63, y + 0.58, color=CLARO)

s = base("Perspectivas", "Este trabajo abre nuevas preguntas para seguir investigando.", "Respaldo",
         "Hace falta más investigación. Que la stevia sea natural y no aporte calorías no alcanza para decir que es segura, sobre todo durante el "
         "desarrollo, que es cuando más se consume por unidad de peso. Falta estudiarla en hembras a largo plazo, a distintas dosis, y entender los "
         "mecanismos. El detalle está en la diapositiva de respaldo «Perspectivas: detalle».")
for i, (a, b) in enumerate((("Hembras", "efectos neurobiológicos a largo plazo y comparación con los machos"),
                            ("Dosis", "distintas dosis de stevia y su contribución a la mayor susceptibilidad de la etapa juvenil"),
                            ("Mecanismos", "sistema GABAérgico a largo plazo; diferenciación, maduración y supervivencia de las neuronas nuevas"))):
    x = 0.7 + i * 4.1
    if i:
        linea(s, x - 0.35, 2.45, x - 0.35, 4.75, color=CLARO)
    texto(s, x, 2.4, 3.6, 0.6, a, 30, fuente=SERIF)
    texto(s, x, 3.15, 3.5, 1.7, b, 20, interlinea=1.15)
linea(s, 0.7, 5.3, 3.2, 5.3)
texto(s, 0.7, 5.42, 11.93, 1.1, [("→  ", {}), ("Próximo paso: evaluar en profundidad la seguridad de la stevia como alternativa al azúcar, sobre todo durante "
                                             "el desarrollo.", {"negrita": True})], 22, interlinea=1.1)

s = base("Perspectivas: detalle", "", "Respaldo", "Lo que sigue a este trabajo.")
puntos(s, (("Neurogénesis hipocampal", "integrar los resultados obtenidos con stevia con los previamente obtenidos con sacarosa y profundizar en el estudio "
            "de la diferenciación, maduración y supervivencia neuronal.", ""),
           ("Sistema GABAérgico", "evaluar si las modificaciones en la expresión de calretinina y parvalbúmina observadas durante la exposición a ambos "
            "endulzantes persisten a largo plazo.", ""),
           ("Diferencias entre sexos", "evaluar los efectos neurobiológicos a largo plazo en hembras y compararlos con los obtenidos en machos.", ""),
           ("Dosis y edad de exposición", "evaluar los efectos de la stevia a distintas dosis y determinar la contribución de la dosis a la mayor "
            "susceptibilidad observada durante la etapa juvenil.", ""),
           ("Análisis multivariado", "extender el análisis a las variables conductuales obtenidas mediante las pruebas de open field y NOR, con el "
            "objetivo de identificar perfiles neuroconductuales asociados a cada tratamiento y edad de exposición.", "")), y=1.5, tam=19, sep=12)

resultado("SLR: tasa de exploración", "El mismo resultado que el DI, expresado como tasa (DI = 2 × tasa − 1).", "Respaldo", "slr_tasa", (), ley=None,
          caja_fig=(0.7, 2.1, 11.9, 4.4))
resultado("SLR: diferencias entre grupos", "Diferencias de medias del DI con su intervalo de confianza del 95% (Tukey).", "Respaldo", "slr_tukey", (), ley=None,
          caja_fig=(0.7, 2.1, 11.9, 4.4))

s = base("El extracto de stevia: composición", "Glucósidos de esteviol por HPLC; fenoles, flavonoides y taninos por espectrofotometría; actividad antioxidante por DPPH.", "Respaldo",
         "El extracto está caracterizado químicamente. Además de los glucósidos de esteviol, que dan el dulzor, tiene fenoles y flavonoides con "
         "actividad antioxidante. Por eso los efectos no se pueden atribuir solo a los glucósidos.")
for i, (a, b) in enumerate((("Esteviósido", "3,80 ± 0,29 mg/mL"), ("Rebaudiósido A", "1,47 ± 0,10 mg/mL"), ("Rebaudiósido C", "0,25 ± 0,02 mg/mL"),
                            ("Glucósidos de esteviol totales", "5,52 ± 0,42 mg/mL"), ("Fenoles", "2,99 ± 0,38 mg GAE/mL"), ("Flavonoides", "1,49 ± 0,17 mg QE/mL"),
                            ("Taninos", "1,73 ± 0,11 mg GAE/mL"), ("Actividad antioxidante (DPPH), IC50", "14,04 ± 0,56 µg/mL"))):
    y = 2.2 + i * 0.46
    texto(s, 0.7, y, 6.0, 0.42, [(a, {"negrita": i == 3})], 18, fuente=SERIF)
    texto(s, 7.0, y + 0.03, 5.6, 0.42, [(b, {"negrita": i == 3})], 17, mayus=False)
    linea(s, 0.7, y + 0.41, 12.63, y + 0.41, color=CLARO)
pie(s, "Laboratorio Central de la FCEQyN, Universidad Nacional de Misiones. Extracto sin diluir; media ± SEM, n = 3. La bebida es este extracto al 4% (v/v).")


# Sol, 11 dic. 2026: pasa al respaldo.
s = base("Random Forest: de a dos tratamientos", "Cada endulzante se distingue del control, pero ningún grupo es un perfil aparte.", "Respaldo",
         "Efectos reales pero sutiles, como se espera de una intervención nutricional. Recaudo: saqué del modelo la distancia del día 1 porque "
         "delataba la cohorte, no el tratamiento.")
for i, (n, a, b) in enumerate((("0,67", "Control vs. sacarosa", "azar 0,50; p = 0,010"), ("0,67", "Control vs. stevia", "azar 0,50; p = 0,002"),
                               ("0,46", "Los tres tratamientos", "azar 0,33; p = 0,080"))):
    x = 0.7 + i * 4.1
    if i:
        linea(s, x - 0.35, 2.5, x - 0.35, 4.6, color=CLARO)
    texto(s, x, 2.3, 3.6, 1.2, n, 64, fuente=SERIF)
    texto(s, x, 3.65, 3.6, 1.2, [(a + "\n", {"tam": 21}), (b, {"tam": 17, "color": GRIS})], 21, interlinea=1.2)
texto(s, 0.7, 5.35, 11.5, 0.8, "Recaudo: la distancia recorrida el día 1 se excluyó del modelo porque permitía identificar la cohorte (0,83), no el tratamiento.",
      18, color=GRIS, interlinea=1.2)
pie(s, "Exactitud balanceada; prueba de permutación de etiquetas.")

resultado("Clustering jerárquico", "Sin conocer el tratamiento, el método armó dos grupos de animales, y los dos mezclan los tres tratamientos.",
          "Respaldo", "ml_clusters",
          (("Cómo se armó", None, "une a los animales más parecidos, sin saber su tratamiento; la mejor división es en dos clusters."),
           ("Resultado", None, "los dos mezclan los tres tratamientos (ARI ≤ 0,10)."),
           ("Qué significa", None, "los efectos son sutiles: no forman perfiles separados.")),
          "Clustering jerárquico de Ward sobre las 5 medidas estandarizadas; número de clusters elegido por el coeficiente de silueta.",
          caja_fig=(0.7, 2.4, 7.2, 3.4), n="n = 117 animales",
          notas_orador="El clustering agrupa a los animales por parecido, sin saber qué tomó cada uno. La mejor división fue en dos grupos. Si el "
          "tratamiento definiera perfiles bien distintos, cada cluster tendría sobre todo un color. Pero los dos mezclan los tres tratamientos. "
          "Los efectos existen, como mostró el PCA, pero son sutiles: no alcanzan para separar a los animales en grupos propios.")

# Thiago, 15 dic. 2026: las cuatro de discusión que sacó Sol (14 dic.) quedan al final del respaldo.
s = base("Discusión: efectos de la stevia sobre la conducta de tipo ansioso", "El efecto de tipo ansiolítico de la stevia se manifiesta a largo plazo.",
         "Respaldo", "Lo interesante es el contraste en el tiempo. Mientras toman stevia, los machos juveniles no cambian su conducta de tipo "
         "ansioso; el cambio aparece a largo plazo. En hembras, el mismo extracto ya es ansiolítico durante la exposición. Con la sacarosa pasa al revés.",
         tam_titulo=28)
puntos(s, (("Durante la exposición", "el consumo de stevia no modifica la conducta de tipo ansioso en machos juveniles.",
            "Marchena-Rey et al., en prensa (International Journal of Molecular Sciences)"),
           ("A largo plazo", "la exposición a stevia ejerce un efecto de tipo ansiolítico, independientemente de la edad de exposición.", ""),
           ("Posibles diferencias entre sexos", "en hembras, el mismo extracto de stevia ejerce un efecto ansiolítico durante el período de exposición.",
            "Kruse et al., 2025"),
           ("Contraste con la sacarosa", "la exposición juvenil a sacarosa ejerce un efecto de tipo ansiolítico durante el consumo, pero de tipo "
            "ansiogénico a largo plazo.", "Rey et al., 2024; Kruse et al., 2019")), y=2.0, tam=18, sep=11,
       cierre="Los efectos diferenciales de la stevia y la sacarosa sobre la conducta de tipo ansioso sugieren que ambos endulzantes podrían "
              "modular de manera distinta los circuitos neuronales implicados en la regulación emocional.")

# En las diapositivas de discusión y conclusiones va lo esencial, como ayuda de memoria; la redacción completa (revisada por Sol) queda en las notas.
s = base("Discusión: stevia y memoria de reconocimiento (NOR)", "Las alteraciones de la memoria de reconocimiento asociadas a la stevia son acotadas: "
         "dependen de la edad de exposición y del intervalo de retención.", "Respaldo",
         "Antecedentes: la mayoría de los estudios evalúan la memoria durante el período de consumo de stevia, con resultados dispares; existe escasa "
         "evidencia sobre sus efectos a largo plazo. Contraste con la sacarosa: mientras que la exposición juvenil a sacarosa compromete la memoria de "
         "reconocimiento a corto y largo plazo y la memoria a largo plazo persistente, las alteraciones asociadas a la stevia son más acotadas, sin cambios "
         "significativos en la memoria a largo plazo persistente, e independientes de la edad de exposición. Posibles mecanismos neurobiológicos: durante la exposición juvenil, la stevia incrementa la expresión "
         "de calretinina en la corteza prefrontal medial, mientras que la sacarosa modifica la expresión de calretinina y parvalbúmina tanto en la corteza "
         "prefrontal medial como en el hipocampo (Marchena-Rey et al., en prensa, IJMS). Implicancias funcionales: estas poblaciones de interneuronas "
         "GABAérgicas desempeñan un papel relevante en la modulación de los circuitos neuronales involucrados en los procesos de memoria.", tam_titulo=30, tam_idea=19)
puntos(s, (("Antecedentes", "casi todos los estudios evalúan la memoria durante el consumo; a largo plazo, la evidencia es escasa.", ""),
           ("Stevia frente a sacarosa", "un solo tipo de memoria alterado y memoria a largo plazo persistente conservada, independientemente de la edad de exposición; con sacarosa juvenil, todos los tipos de memoria.", ""),
           ("Posible mecanismo", "interneuronas GABAérgicas. Durante la exposición juvenil, la stevia aumenta la calretinina en la corteza prefrontal medial.",
            "Marchena-Rey et al., en prensa (IJMS)")), y=2.3, tam=20, sep=16,
       cierre="Las alteraciones de la stevia son más acotadas que las de la sacarosa.", tam_cierre=22)

s = base("Discusión: SLR y neurogénesis hipocampal", "La separación de patrones espaciales depende de la neurogénesis del giro dentado, sobre todo "
         "con alta demanda cognitiva.", "Respaldo",
         "Sustrato neurobiológico: la neurogénesis del giro dentado desempeña un papel relevante en la separación de patrones espaciales, particularmente "
         "en condiciones de alta demanda cognitiva. Sacarosa: la exposición durante ambas etapas de la vida compromete la discriminación espacial en "
         "condiciones de alta demanda cognitiva (s-SLR), acompañada de una disminución del número de neuroblastos en proliferación. Stevia: no se detectan "
         "alteraciones significativas en la separación de patrones espaciales, independientemente de la edad de exposición y de la demanda cognitiva; "
         "asimismo, la exposición juvenil incrementa el número de neuronas inmaduras (DCX+), sus prolongaciones y las neuronas migratorias, "
         "sin modificar la proliferación celular "
         "ni el número de neuroblastos en proliferación (Ki67+/DCX+). Antecedentes: los resultados obtenidos con sacarosa concuerdan parcialmente con los "
         "de Reichelt et al. (2016), quienes describieron alteraciones en la separación de patrones espaciales en condiciones de alta demanda cognitiva. "
         "Especificidad funcional: la diferente participación de la neurogénesis hipocampal en la SLR y la NOR podría explicar, al menos en parte, la "
         "disociación entre los resultados de ambas pruebas. Cierre: los resultados sugieren que la sacarosa y la stevia modulan diferencialmente "
         "distintas etapas de la neurogénesis hipocampal, con posibles implicancias sobre la capacidad de separación de patrones espaciales.",
         tam_titulo=32, tam_idea=19)
XA, XB, WC = 3.1, 8.05, 4.55  # columnas: conducta y células
texto(s, XA, 2.2, WC, 0.4, "Separación de patrones (SLR)", 17, color=GRIS)
texto(s, XB, 2.2, WC, 0.4, "Neurogénesis hipocampal", 17, color=GRIS)
linea(s, 0.7, 2.62, 12.63, 2.62, grosor=1)
for i, (nombre, col, a, b) in enumerate((
        ("Sacarosa", ROJO, [("↓  ", {"negrita": True, "color": ROJO}), ("discriminación en la s-SLR, en las dos edades", {})],
         [("↓  ", {"negrita": True, "color": ROJO}), ("proliferación y neuroblastos en proliferación", {})]),
        ("Stevia", VERDE, [("=  ", {"negrita": True, "color": GRIS}), ("sin alteraciones, en ninguna edad ni demanda", {})],
         [("↑  ", {"negrita": True, "color": VERDE}), ("neuronas inmaduras y prolongaciones (juvenil)", {})]))):
    y = 2.72 + i * 1.0
    texto(s, 0.7, y, 2.3, 0.9, [(nombre, {"negrita": True})], 24, color=col, ancla=MSO_ANCHOR.MIDDLE)
    texto(s, XA, y, WC, 0.9, a, 20, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05, mayus=False)
    texto(s, XB - 0.45, y, 0.4, 0.9, "↔", 24, color=GRIS, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE, mayus=False)
    texto(s, XB, y, WC, 0.9, b, 20, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05, mayus=False)
    linea(s, 0.7, y + 0.95, 12.63, y + 0.95, color=CLARO)
texto(s, 0.7, 4.9, 11.93, 0.7, [("El NOR depende menos de la neurogénesis:", {"negrita": True}),
                                (" eso explicaría, al menos en parte, la disociación entre las dos pruebas.", {}),
                                ("   Sacarosa: coincide en parte con Reichelt et al., 2016", {"color": GRIS, "tam": 14})], 19, interlinea=1.1)
linea(s, 0.7, 5.85, 3.2, 5.85)
texto(s, 0.7, 5.97, 11.93, 0.9, [("→  ", {}), ("La sacarosa y la stevia modulan etapas distintas de la neurogénesis hipocampal.", {"negrita": True})], 22,
      interlinea=1.1)

s = base("Discusión general: la etapa juvenil", "La etapa juvenil constituye una ventana de particular susceptibilidad a los efectos de los endulzantes.",
         "Respaldo",
         "Reflexión integradora. Los resultados sugieren que la etapa juvenil constituye una ventana de particular susceptibilidad a los efectos de los "
         "endulzantes. Esta susceptibilidad se manifiesta en modificaciones persistentes del patrón de consumo de agua, en una mayor amplitud de las "
         "alteraciones neuroconductuales inducidas por la sacarosa y en cambios en la neuroplasticidad hipocampal asociados a la exposición a stevia. "
         "En conjunto, estos hallazgos ponen de manifiesto la importancia de considerar la edad de exposición al evaluar los efectos neurobiológicos a "
         "largo plazo de los componentes de la dieta.", tam_titulo=34)
for i, (a, col, b) in enumerate((("Consumo de agua", NEGRO, "modificaciones persistentes del patrón de consumo, después de retirar los endulzantes"),
                                 ("Sacarosa", ROJO, "mayor amplitud de las alteraciones neuroconductuales"),
                                 ("Stevia", VERDE, "cambios en la neuroplasticidad hipocampal: más neuronas inmaduras"))):
    x = 0.7 + i * 4.1
    if i:
        linea(s, x - 0.35, 2.45, x - 0.35, 4.55, color=CLARO)
    texto(s, x, 2.4, 3.6, 0.6, a, 30, fuente=SERIF, color=col)
    texto(s, x, 3.15, 3.5, 1.5, b, 20, interlinea=1.15)
texto(s, 0.7, 4.8, 11.93, 0.4, "Posible contribución: los juveniles consumieron entre 2,4 y 2,8 veces más por unidad de peso corporal.", 17, color=GRIS)
linea(s, 0.7, 5.45, 3.2, 5.45)
texto(s, 0.7, 5.57, 11.93, 1.1, [("→  ", {}), ("Es importante considerar la edad de exposición al evaluar los efectos neurobiológicos a largo plazo "
                                             "de los componentes de la dieta.", {"negrita": True})], 22, interlinea=1.1)

# ============================================ respaldo: observaciones del jurado (16 dic. 2026)
def _circulo(s, xc, yc, color, lleno, d=0.40):
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(xc - d / 2), Inches(yc - d / 2), Inches(d), Inches(d))
    o.shadow.inherit = False
    if lleno:
        o.fill.solid()
        o.fill.fore_color.rgb = color
    else:
        o.fill.background()
    o.line.color.rgb, o.line.width = color, Pt(2.25)


def _grilla(s, columnas, paneles):
    """por grupo e intervalo: círculo lleno = supera el azar; vacío = no se detecta reconocimiento"""
    for k, (edad, filas) in enumerate(paneles):
        x = 0.7 + k * 6.25
        texto(s, x, 1.95, 2.2, 0.5, edad, 25, fuente=SERIF)
        paso = 3.5 / len(columnas)
        for j, c in enumerate(columnas):
            texto(s, x + 2.0 + j * paso, 2.0, paso, 0.42, c, 17, color=GRIS, alin=PP_ALIGN.CENTER, mayus=False)
        linea(s, x, 2.5, x + 5.5, 2.5, grosor=1)
        for i, (nombre, col, celdas) in enumerate(filas):
            y = 2.56 + i * 0.84
            texto(s, x, y, 2.0, 0.8, [(nombre, {"negrita": True})], 19, color=col, ancla=MSO_ANCHOR.MIDDLE)
            for j, c in enumerate(celdas):
                _circulo(s, x + 2.0 + (j + 0.5) * paso, y + 0.4, col, bool(c))
            linea(s, x, y + 0.82, x + 5.5, y + 0.82, color=CLARO)
    _circulo(s, 0.86, 5.35, NEGRO, True, 0.24)
    texto(s, 1.1, 5.18, 3.3, 0.35, "supera el azar", 15, ancla=MSO_ANCHOR.MIDDLE, mayus=False)
    _circulo(s, 4.0, 5.35, NEGRO, False, 0.24)
    texto(s, 4.24, 5.18, 6.0, 0.35, "no se detecta reconocimiento", 15, ancla=MSO_ANCHOR.MIDDLE, mayus=False)


s = base("¿Por qué el contraste contra el azar solo en los controles?",
         "Dos niveles: validar la prueba con los controles y medir contra ellos el efecto del tratamiento.", "Respaldo",
         # Respuesta de Sol (17 dic. 2026): el 0,5 es el valor teórico esperado, no un grupo hipotético; la prueba t de una muestra
         # está diseñada para eso. No conceder que contrastar contra el entrenamiento sea más riguroso: responde otra pregunta.
         "Si preguntan por qué el azar se contrasta solo en los controles. El 0,5 no es un grupo experimental hipotético: es el valor esperado cuando "
         "el animal explora los dos objetos por igual, por definición del índice. La prueba t de una muestra está diseñada justamente para contrastar "
         "un conjunto de observaciones contra un valor de referencia fijo, y la dispersión que entra en el análisis es la de los animales. El análisis "
         "se planteó en dos niveles: primero validar el paradigma con los controles y después medir contra ellos el efecto del tratamiento y de la "
         "edad. Sobre comparar contra la fase de muestreo: en el muestreo los dos objetos son idénticos, así que ese valor no mide discriminación de "
         "la novedad sino preferencia basal de posición, y su valor esperado también es 0,5; como no difirió entre grupos, usarla de referencia no "
         "cambiaría el resultado. Contrastar cada grupo contra el azar es complementario y se incorpora al artículo en preparación.", tam_titulo=31)
puntos(s, (("El 0,5 no es un grupo: es el valor esperado", "la tasa es el tiempo en el objeto nuevo sobre el total. Si el animal explora los dos "
            "objetos por igual, vale 0,5 por definición. En la SLR el índice de discriminación vale 0.", ""),
           ("La prueba t de una muestra contrasta contra un valor fijo", "es para lo que está diseñada: la dispersión que entra es la de los animales. "
            "Que el 0,5 no tenga dispersión propia no es una objeción al método.", ""),
           ("El análisis, en dos niveles", "primero se validó el paradigma: los controles de cada edad reconocen la novedad. Después, los controles "
            "son la referencia para medir el efecto del tratamiento y de la edad (ANOVA de dos vías y Tukey).", ""),
           ("Contra la fase de muestreo: otra pregunta", "ahí los dos objetos son idénticos: ese valor no mide discriminación de la novedad sino "
            "preferencia basal de posición, cuyo valor esperado también es 0,5, y no difirió entre grupos.", "")),
        y=2.05, tam=17, sep=9,
        cierre="Dos preguntas distintas, no una mejor que la otra: si el grupo recuerda y si el tratamiento cambió la memoria.", tam_cierre=20)

s = base("NOR: ¿cada grupo reconoce el objeto nuevo?", "Lo calculé al leer sus observaciones: cada grupo contra el azar, y no solo contra su control.",
         "Respaldo",
         "Si insisten con que no se informa qué grupos tienen memoria. Tasas y p contra 0,5, sin corregir. Juveniles: control 0,63, 0,72 y 0,68 "
         "(p < 0,0001); sacarosa 0,49 (p = 0,89), 0,57 (p = 0,074) y 0,51 (p = 0,83); stevia 0,59 (p = 0,005), 0,56 (p = 0,021) y 0,58 (p = 0,005). "
         "Adultos: control 0,70, 0,65 y 0,66 (p < 0,002); sacarosa 0,69, 0,74 y 0,72 (p < 0,001); stevia 0,55 (p = 0,17), 0,71 (p < 0,0001) y 0,61 "
         "(p = 0,045). Coincide con lo que concluimos: la sacarosa juvenil es el único grupo sin reconocimiento detectable en ningún intervalo. "
         "La stevia juvenil a las 24 h reconoce el objeto nuevo, aunque menos que su control.", tam_titulo=33)
_grilla(s, ("2 h", "24 h", "7 días"),
        (("Juvenil", (("Control", AZUL, (1, 1, 1)), ("Sacarosa", ROJO, (0, 0, 0)), ("Stevia", VERDE, (1, 1, 1)))),
         ("Adulto", (("Control", AZUL, (1, 1, 1)), ("Sacarosa", ROJO, (1, 1, 1)), ("Stevia", VERDE, (0, 1, 1))))))
linea(s, 0.7, 5.72, 3.2, 5.72)
texto(s, 0.7, 5.84, 11.93, 1.0, [("→  ", {}), ("La sacarosa juvenil es el único grupo sin reconocimiento detectable en ningún intervalo; "
                                               "la stevia lo pierde en un solo intervalo por edad.", {"negrita": True})], 20, interlinea=1.1)
pie(s, "Prueba t de una muestra contra 0,5, sin corregir por comparaciones múltiples; n = 9–10 por grupo. Análisis posterior a la entrega.")

s = base("NOR: evaluaciones sucesivas", "Cada animal hizo los cuatro ensayos, con un objeto nuevo distinto cada vez.", "Respaldo",
         "Si preguntan si una evaluación afecta a la siguiente. El protocolo es el publicado por el laboratorio (Coirini et al., 2022) y está "
         "validado en la literatura. Todos los grupos pasaron por la misma secuencia, así que la comparación entre grupos dentro de cada intervalo "
         "es válida, que es la comparación en la que se apoyan las conclusiones. Lo que no se puede separar es el efecto del paso del tiempo del de "
         "las evocaciones previas; por eso no se comparan los intervalos entre sí. Para separarlo haría falta un grupo distinto por intervalo.")
for k, (foto, rot) in enumerate((("t1", "Muestreo"), ("t2", "2 h"), ("t3", "24 h"), ("t4", "7 días"))):
    x = 1.0 + k * 3.0
    s.shapes.add_picture(os.path.join(IMG, "nor_foto_" + foto + ".png"), Inches(x), Inches(1.95), width=Inches(1.9), height=Inches(1.53))
    texto(s, x, 3.52, 1.9, 0.35, rot, 17, alin=PP_ALIGN.CENTER, mayus=False)
    if k:
        linea(s, x - 0.95, 2.72, x - 0.15, 2.72, grosor=1.5, flecha=True)
for k, (a, b) in enumerate((("Qué permite concluir", "las diferencias entre grupos dentro de cada intervalo: todos pasaron por la misma "
                             "secuencia. Es la comparación que sostiene las conclusiones."),
                            # Sol, 17 dic. 2026: el diseño mide el desempeño, no los mecanismos de cada fase.
                            ("Qué no", "separar el paso del tiempo de las evocaciones previas, ni distinguir consolidación de reconsolidación o "
                             "mantenimiento: lo que se mide es el desempeño. Haría falta una cohorte por intervalo."))):
    x = 0.7 + k * 6.25
    texto(s, x, 4.05, 5.6, 0.45, a, 22, fuente=SERIF)
    texto(s, x, 4.52, 5.6, 1.1, b, 17, interlinea=1.08)
linea(s, 0.7, 5.8, 3.2, 5.8)
texto(s, 0.7, 5.92, 11.93, 0.9, [("→  ", {}), ("Protocolo publicado y validado (Coirini et al., 2022).", {"negrita": True})], 21)

s = base("NOR: ¿y si un objeto llama más la atención?", "En la fase de muestreo los dos objetos son idénticos.", "Respaldo",
         # Respuesta de Sol (17 dic. 2026): identidad y secuencia constantes; en el muestreo los dos objetos son idénticos, así que ahí
         # no corresponde un índice de discriminación; lo único que no puede descartarse es que el tratamiento cambie el interés por un estímulo.
         "Si preguntan por la saliencia de los objetos. La identidad de los objetos y el orden en que se presentaron fueron los mismos en todos los "
         "grupos, y las combinaciones y las ubicaciones se contrabalancearon entre animales: un objeto más llamativo afectaría a todos por igual y no "
         "explicaría una diferencia entre grupos. En la fase de muestreo los dos objetos son idénticos y ambos igualmente novedosos, así que ahí no "
         "corresponde un índice de discriminación de la novedad; lo que sí se evaluó es la preferencia basal, con un ANOVA de tres vías, sin efecto de "
         "la posición ni del tratamiento. Lo único que no se puede descartar es que el tratamiento cambie el interés por ciertos estímulos; no invalida "
         "el resultado, pero lo distingue de un efecto estrictamente de memoria.", tam_titulo=34)
figura(s, "nor_t1", 0.7, 2.0, 7.1, 4.2)
leyenda(s, 8.2, 2.1)
linea(s, 8.2, 2.58, 12.63, 2.58, color=CLARO)
apuntes(s, (("En el muestreo no hay novedad que discriminar", None, "los dos objetos son idénticos: ahí no corresponde un índice de discriminación. "
             "La preferencia basal no mostró efecto de la posición (p = 0,19) ni del tratamiento (p = 0,96)."),
            ("Mismos objetos y misma secuencia", None, "para todos los grupos, con las ubicaciones contrabalanceadas: un objeto más llamativo "
             "afectaría a todos por igual."),
            ("Lo que no se puede descartar", None, "que el tratamiento cambie el interés por ciertos estímulos; no invalida el resultado, pero lo "
             "distingue de un efecto de memoria.")), y=2.74, tam=14, sep=7)
pie(s, "Fase de muestreo (T1): tiempo de exploración de cada uno de los dos objetos idénticos. ANOVA de tres vías (edad × tratamiento × posición).")

s = base("SLR: qué es lo novedoso", "La posición cambia; el objeto es una copia idéntica.", "Respaldo",
         "Si preguntan por la palabra «objeto novedoso» en la SLR, o por el contraste contra el azar. Las pruebas de memoria se fundamentan en la "
         "preferencia de los roedores por explorar la novedad, que puede ser un objeto nuevo, como en el NOR, o una localización nueva del mismo "
         "objeto, como acá. En la s-SLR la configuración del día 2 se parece mucho a la del día 1: el animal distingue dos patrones espaciales "
         "parecidos, y por eso las claves ambientales se mantienen durante todo el experimento. El contraste contra el azar sigue la misma lógica que "
         "en el NOR: valida la prueba en los controles, y la conclusión sale de comparar cada grupo con el control de su edad.", tam_titulo=34)
puntos(s, (("La novedad es la posición", "el objeto del día 2 es una copia idéntica; lo que cambia es dónde está. Las pruebas de memoria se basan en "
            "la preferencia de los roedores por la novedad: un objeto nuevo en el NOR, una localización nueva en la SLR.", ""),
           ("Separación de patrones", "en la s-SLR la configuración del día 2 se parece mucho a la del día 1: el animal distingue dos patrones "
            "espaciales parecidos. Por eso las claves ambientales se mantienen durante todo el experimento.", ""),
           ("Contra el azar (DI = 0)", "se informó en los grupos control, que discriminaron la posición novedosa en las dos configuraciones "
            "(p entre 0,001 y 0,007).", ""),
           ("El análisis central", "cada grupo contra el control de su edad: la sacarosa difiere y la stevia no.", "")),
        y=2.1, tam=18, sep=10,
        cierre="Misma lógica que en el NOR: el azar valida la prueba; la conclusión sale de la comparación con el control.", tam_cierre=20)

# ===================================================== guion en las notas del orador
# Pedido de Thiago (9 dic. 2026): cada diapositiva principal lleva en sus notas el texto del guion (guion_oral.tex):
# primero qué señalar y después qué decir. La nota que ya tenía la diapositiva queda debajo, como "Nota".
# Las dudas para Sol (\duda) no se copian.
import re


def _llave(s, i):
    """Devuelve (contenido, fin) del grupo {…} que abre en s[i]."""
    assert s[i] == "{"
    n = 0
    for j in range(i, len(s)):
        n += {"{": 1, "}": -1}.get(s[j], 0)
        if n == 0:
            return s[i + 1:j], j + 1
    raise ValueError("llave sin cerrar")


def _plano(t):
    t = t.replace("``", "“").replace("''", "”").replace("---", "—").replace("--", "–")
    t = t.replace("\\ldots", "…").replace("\\pausa", "[pausa]").replace("\\%", "%").replace("\\,", " ").replace("~", " ")
    t = t.replace("\\&", "&").replace("\\\\", "\n")
    t = re.sub(r"\$([^$]*)\$", r"\1", t)
    for _ in range(3):
        t = re.sub(r"\\(?:textbf|textit|emph|text|mathrm|textsuperscript|textsubscript)\{([^{}]*)\}", r"\1", t)
    t = t.replace("^{+}", "+").replace("^+", "+").replace("_{", "").replace("\\times", "×").replace("\\geq", "≥").replace("\\leq", "≤")
    t = re.sub(r"[ \t]*\n[ \t]*", "\n", t)
    t = re.sub(r"(?<!\n)\n(?!\n)", " ", t)          # saltos simples de LaTeX → espacio
    t = re.sub(r"\n{2,}", "\n\n", t)
    t = re.sub(r" {2,}", " ", t)
    return t.strip()


def guion_por_diapositiva(ruta):
    g = open(ruta, encoding="utf-8").read()
    fin = g.index("\\section*{Dudas")
    pos = [m.start() for m in re.finditer(r"\\diapo\{", g)]
    out = {}
    for k, a in enumerate(pos):
        b = pos[k + 1] if k + 1 < len(pos) else fin
        num, i = _llave(g, a + len("\\diapo"))
        _, i = _llave(g, i)
        _, i = _llave(g, i)
        cuerpo = g[i:b]
        cuerpo = re.split(r"\\section\*", cuerpo)[0]
        partes = []
        j = 0
        while True:
            m = re.compile(r"\\senalar\{|\\begin\{decir\}|\\duda\{").search(cuerpo, j)
            if not m:
                break
            if m.group(0) == "\\begin{decir}":
                e = cuerpo.index("\\end{decir}", m.end())
                partes.append(_plano(cuerpo[m.end():e]))
                j = e + len("\\end{decir}")
            else:
                contenido, j = _llave(cuerpo, m.end() - 1)
                if m.group(0) == "\\senalar{":
                    partes.append("[Señalar: " + _plano(contenido) + "]")
        out[int(num)] = "\n\n".join(p for p in partes if p)
    return out


GUION = guion_por_diapositiva(os.path.join(AQUI, "guion_oral.tex"))
assert sorted(GUION) == list(range(1, PRINCIPALES + 1)), "el guion no tiene una entrada por diapositiva principal"
for k, sl in enumerate(list(prs.slides)[:PRINCIPALES], start=1):
    anterior = sl.notes_slide.notes_text_frame.text.strip() if sl.has_notes_slide else ""
    texto_notas = GUION[k]
    if anterior and anterior not in texto_notas:
        texto_notas += "\n\n———\nNota: " + anterior
    sl.notes_slide.notes_text_frame.text = texto_notas
    assert "\\" not in texto_notas, (k, texto_notas[:200])

SALIDA = os.path.join(AQUI, "Defensa PFC - Thiago Sayegh.pptx")
prs.save(SALIDA)
print(PRINCIPALES, "diapositivas principales;", len(prs.slides), "en total")
