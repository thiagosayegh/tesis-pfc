"""Muestra de estilo (3 diapositivas) para elegir el diseño de la defensa.
Criterio: título corto, una frase con la idea, la figura grande y rótulos sobre la figura.
Sin tarjetas, sin recuadros de color, sin píldoras. Color solo para los grupos (los de las figuras de Prism)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
SERIF, SANS = "Georgia", "Franklin Gothic Book"
NEGRO, GRIS, CLARO = RGBColor(0x14, 0x14, 0x14), RGBColor(0x6B, 0x6B, 0x6B), RGBColor(0xC4, 0xC4, 0xC4)
AZUL, ROJO, VERDE = RGBColor(0, 0, 255), RGBColor(255, 0, 0), RGBColor(0, 160, 0)
SECCIONES = ["Problema", "Diseño", "Consumo", "Open field", "NOR", "SLR", "Neurogénesis", "Multivariado", "Conclusiones"]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def texto(s, x, y, w, h, partes, tam, fuente=SANS, color=NEGRO, alin=PP_ALIGN.LEFT, interlinea=1.08, ancla=MSO_ANCHOR.TOP):
    """partes: cadena o lista de (texto, {negrita, cursiva, color}); '\n' separa párrafos."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancla
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    if isinstance(partes, str):
        partes = [(partes, {})]
    p = tf.paragraphs[0]
    p.alignment, p.line_spacing = alin, interlinea
    for t, f in partes:
        trozos = t.split("\n")
        for i, tr in enumerate(trozos):
            if i:
                p = tf.add_paragraph()
                p.alignment, p.line_spacing = alin, interlinea
            if not tr:
                continue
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


def base(titulo, idea, seccion, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    texto(s, 0.7, 0.5, 11.9, 0.7, titulo, 34, fuente=SERIF)
    texto(s, 0.7, 1.22, 10.6, 0.8, idea, 18, color=GRIS, interlinea=1.12)
    # recorrido de la charla: la sección actual en negro
    partes = []
    for i, sec in enumerate(SECCIONES):
        partes.append((sec, {"color": NEGRO if sec == seccion else CLARO, "negrita": sec == seccion}))
        if i < len(SECCIONES) - 1:
            partes.append(("   ·   ", {"color": CLARO}))
    texto(s, 0.7, 7.08, 11.0, 0.25, partes, 10)
    texto(s, 12.0, 7.08, 0.63, 0.25, str(n), 10, color=GRIS, alin=PP_ALIGN.RIGHT)
    return s


# ---------------------------------------------------------------- 1. portada
s = prs.slides.add_slide(prs.slide_layouts[6])
texto(s, 0.9, 0.9, 9, 0.3, "Proyecto Final de Carrera  ·  Bioingeniería  ·  ITBA", 13, color=GRIS)
texto(s, 0.9, 1.75, 10.6, 2.7,
      [("Efectos neurobiológicos a largo plazo\nde la exposición a ", {}), ("Stevia rebaudiana", {"cursiva": True}),
       ("\ndurante la etapa juvenil y la adultez", {})], 44, fuente=SERIF, interlinea=1.1)
linea(s, 0.9, 4.75, 3.4, 4.75, grosor=1)
texto(s, 0.9, 5.0, 8, 0.4, "Thiago Sayegh", 22)
texto(s, 0.9, 5.5, 9, 0.7, "Tutora: Dra. María Sol Kruse\nLaboratorio de Neurobiología, IByME-CONICET", 15, color=GRIS, interlinea=1.25)
s.shapes.add_picture(os.path.join(IMG, "logo_itba.png"), Inches(10.05), Inches(6.2), height=Inches(0.72))
s.shapes.add_picture(os.path.join(IMG, "logo_ibyme.png"), Inches(11.45), Inches(6.2), height=Inches(0.72))

# ------------------------------------------------------- 2. diseño experimental
s = base("Diseño experimental",
         "Dos edades de exposición y tres bebidas. Todo se mide 25 días después del último consumo.", "Diseño", 5)
X0, XM, X1, ALTO = 2.6, 5.5, 8.4, 0.16
for nombre, sub, y, pds in (("Juvenil", "exposición desde PD25", 3.05, ("PD25", "PD50", "PD75")),
                            ("Adulto", "exposición desde PD75", 4.75, ("PD75", "PD100", "PD125"))):
    texto(s, 0.7, y - 0.03, 1.8, 0.35, nombre, 20, fuente=SERIF)
    texto(s, 0.7, y + 0.33, 1.9, 0.25, sub, 11, color=GRIS)
    for i, c in enumerate((AZUL, ROJO, VERDE)):
        caja(s, X0, y + i * ALTO, XM - X0, ALTO, relleno=c)
    caja(s, XM, y, X1 - XM, 3 * ALTO, borde=GRIS)
    texto(s, XM, y, X1 - XM, 3 * ALTO, "solo agua", 14, color=GRIS, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE)
    for x, pd in zip((X0, XM, X1), pds):
        linea(s, x, y + 3 * ALTO, x, y + 3 * ALTO + 0.1, color=GRIS)
        texto(s, x - 0.5, y + 3 * ALTO + 0.13, 1.0, 0.25, pd, 11, color=GRIS, alin=PP_ALIGN.CENTER)
# llaves de las dos etapas
for xa, xb, t in ((X0, XM, "25 días de exposición"), (XM, X1, "25 días sin endulzantes")):
    linea(s, xa + 0.04, 2.72, xb - 0.04, 2.72, color=NEGRO)
    linea(s, xa + 0.04, 2.72, xa + 0.04, 2.82, color=NEGRO)
    linea(s, xb - 0.04, 2.72, xb - 0.04, 2.82, color=NEGRO)
    texto(s, xa, 2.38, xb - xa, 0.3, t, 14, alin=PP_ALIGN.CENTER)
# referencias de color
for i, (c, t) in enumerate(((AZUL, "Agua (control)"), (ROJO, "Sacarosa 10% + agua"), (VERDE, "Extracto de stevia 4% + agua"))):
    caja(s, 2.6 + i * 2.05, 5.98, 0.16, 0.16, relleno=c)
    texto(s, 2.84 + i * 2.05, 5.93, 2.3, 0.28, t, 12)
s.shapes.add_picture(os.path.join(IMG, "botellas_control.png"), Inches(0.75), Inches(3.82), height=Inches(0.78))
texto(s, 1.5, 4.0, 1.1, 0.5, "dos botellas,\nacceso libre", 10, color=GRIS)
# de las dos edades a las mediciones
linea(s, X1, 3.05 + 1.5 * ALTO, 8.85, 3.05 + 1.5 * ALTO, color=GRIS)
linea(s, X1, 4.75 + 1.5 * ALTO, 8.85, 4.75 + 1.5 * ALTO, color=GRIS)
linea(s, 8.85, 3.05 + 1.5 * ALTO, 8.85, 4.75 + 1.5 * ALTO, color=GRIS)
linea(s, 8.85, 4.14, 9.45, 4.14, color=GRIS, flecha=True)
texto(s, 9.65, 2.42, 3.0, 0.3, "Al final, las mediciones", 14)
linea(s, 9.65, 2.78, 12.63, 2.78, color=CLARO)
for i, (a, b, cur) in enumerate((("Open field", "conducta tipo ansiosa", True), ("NOR", "memoria de reconocimiento", False),
                                 ("SLR", "separación de patrones", False), ("Inmunocitoquímica", "PCNA y DCX en el giro dentado", False))):
    texto(s, 9.65, 2.95 + i * 0.7, 3.0, 0.6, [(a + "\n", {"tam": 17, "cursiva": cur, "fuente": SERIF}), (b, {"tam": 11, "color": GRIS})], 17,
          interlinea=1.05)
# la idea que hay que llevarse, apuntando a la etapa sin endulzantes
linea(s, 9.65, 5.82, 12.63, 5.82, color=CLARO)
texto(s, 9.65, 5.95, 3.0, 0.9, "Nada se mide durante el consumo: todo lo que se observa es un efecto a largo plazo.",
      14, fuente=SERIF, interlinea=1.15)

# ------------------------------------------------------------ 3. un resultado
s = base([("Open field", {"cursiva": True}), (": exploración de las zonas centrales", {})],
         "La stevia la aumentó en las dos edades; la sacarosa la redujo solo en los juveniles.",
         "Open field", 11)
L, T, W = 4.35, 2.05, 4.95
K = W / 870  # pulgadas por píxel de la figura (870 x 810 px)
s.shapes.add_picture(os.path.join(IMG, "Fig5_OF_entradas_zona12.png"), Inches(L), Inches(T), width=Inches(W))


def px(x, y):
    return L + x * K, T + y * K


# referencias de color, una sola vez
for i, (c, t) in enumerate(((AZUL, "Control"), (ROJO, "Sacarosa"), (VERDE, "Stevia"))):
    caja(s, 0.7, 2.42 + i * 0.36, 0.16, 0.16, relleno=c)
    texto(s, 0.95, 2.36 + i * 0.36, 2, 0.28, t, 13)
# rótulo de la sacarosa juvenil: llega por arriba de la barra del control
xr, yr = px(365, 612)
linea(s, xr, px(365, 505)[1], xr, yr, color=ROJO, grosor=1.5, flecha=True)
texto(s, 0.7, 4.2, 3.0, 0.8, [("Sacarosa juvenil\n", {"color": ROJO, "tam": 16}), ("menos entradas que su control", {"tam": 13})], 13)
# rótulo de la stevia: las dos barras verdes
xa, ya = px(806, 330)
xj, yj = px(492, 372)
linea(s, 9.75, 3.55, xa + 0.05, ya, color=VERDE, grosor=1.5, flecha=True)
texto(s, 9.85, 3.2, 2.8, 0.8, [("Stevia\n", {"color": VERDE, "tam": 16}), ("más entradas al centro,\nen juveniles y en adultos", {"tam": 13})], 13)
# control de locomoción, en texto
linea(s, 9.85, 5.3, 12.63, 5.3, color=CLARO)
texto(s, 9.85, 5.42, 2.8, 0.9, [("Distancia total recorrida\n", {"tam": 13}), ("sin diferencias entre grupos:\nla locomoción no cambió", {"tam": 12, "color": GRIS})], 13)
texto(s, 0.7, 6.72, 11.9, 0.25,
      "Media ± SEM; n = 7–17 por grupo. ANOVA de dos vías, tratamiento: F(2, 57) = 91,79; p < 0,0001. Tukey: ** p < 0,01; **** p < 0,0001.",
      10, color=GRIS)

prs.save(os.path.join(AQUI, "muestra_estilo.pptx"))
print("ok")
