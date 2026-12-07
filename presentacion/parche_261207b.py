# Pedidos de Thiago del 7 dic. 2026 (segunda tanda). Se corre una vez sobre defensa.py.
#   Preferencia: fórmula del índice como fracción · OF conclusiones: cierre en dos frases · NOR: fundamento corto
#   Cuantificación: sin los parámetros de adquisición y el área DCX+ explicada · IHC stevia en dos diapositivas (A+B, C+D)
#   Multivariado: cada dibujo centrado sobre su columna · "Lo que falta investigar" -> "Perspectivas" · diapositiva final de agradecimiento
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(AQUI, "defensa.py")
s = open(P, encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)


def entre(ini, fin):
    i = s.index(ini)
    return s[i:s.index(fin, i + len(ini))]


# --- Preferencia: fracción dibujada en la columna de la derecha
rep('''(("Índice", None, "endulzada / (endulzada + agua). 1 = solo endulzada; 0,5 = le da igual."),
           ("Sacarosa", ROJO, "0,96 en juveniles y 0,95 en adultos."),''', '''(("Sacarosa", ROJO, "0,96 en juveniles y 0,95 en adultos."),''')
i = s.index('resultado("Preferencia"')
j = s.index("\n\n", i)
bloque = s[i:j]
s = s[:i] + "s = " + bloque + '''
texto(s, 8.2, 3.22, 1.0, 0.7, "Índice =", 18, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
texto(s, 9.25, 3.12, 3.2, 0.35, "endulzada", 17, fuente=SERIF, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM, mayus=False)
linea(s, 9.3, 3.55, 12.4, 3.55, grosor=1)
texto(s, 9.25, 3.6, 3.2, 0.35, "endulzada + agua", 17, fuente=SERIF, alin=PP_ALIGN.CENTER, mayus=False)
texto(s, 8.2, 4.05, 4.43, 0.35, "1 = solo endulzada  ·  0,5 = le da igual", 15, color=GRIS)''' + s[j:]
# los apuntes de Preferencia empiezan más abajo para dejar lugar a la fórmula
rep('''ley=((ROJO, "Sacarosa"), (VERDE, "Stevia")), caja_fig=(1.0, 2.05, 6.4, 4.15), n="n = 7 cajas por grupo")''',
    '''ley=((ROJO, "Sacarosa"), (VERDE, "Stevia")), caja_fig=(1.0, 2.05, 6.4, 4.15), n="n = 7 cajas por grupo", y_apuntes=4.55)''')
rep('''              tam_titulo=36, ancho=11.9, n=None):''', '''              tam_titulo=36, ancho=11.9, n=None, y_apuntes=None):''')
rep('''    if items:
        apuntes(s, items, y=y)''', '''    if items:
        apuntes(s, items, y=y_apuntes or y)''')

# --- OF conclusiones: cierre en dos frases
viejo = entre('texto(s, 0.7, 5.1, 11.9, 1.3, [("→  ", {}), ("El consumo de sacarosa durante la etapa juvenil', "\n\n")
rep(viejo, '''texto(s, 0.7, 5.1, 11.9, 1.3, [("→  ", {}), ("Sacarosa juvenil: efecto de tipo ansiogénico a largo plazo.", {"negrita": True}),
                              ("\\n→  ", {}), ("Stevia: efecto de tipo ansiolítico a largo plazo, en las dos edades.", {"negrita": True})],
      22, interlinea=1.3)''')

# --- NOR: fundamento corto
rep('''("Fundamento", None, "la prueba se basa en la tendencia espontánea de los roedores a explorar la novedad. "
             "La ausencia de esta preferencia sugiere una alteración de la memoria de reconocimiento."),''',
    '''("Fundamento", None, "tendencia espontánea de los roedores a explorar la novedad. "
             "Sin preferencia por lo nuevo → alteración de la memoria de reconocimiento."),''')

# --- Cuantificación
rep('''apuntes(s, (("Área DCX+", None, "porcentaje del área de la capa granular, sin la SGZ, ocupado por la marca de DCX (umbral automático "
            "de Fiji): refleja las prolongaciones y las neuronas que migran hacia la capa granular."),), x=0.7, y=5.95, w=7.0, tam=14, sep=4)''',
    '''apuntes(s, (("Área DCX+", None, "qué porcentaje de la capa granular está ocupado por la marca de DCX. Se mide sin la SGZ, donde están los "
            "cuerpos de estas neuronas: así el área refleja sus prolongaciones y las neuronas que migran hacia la capa granular."),),
        x=0.7, y=5.95, w=7.0, tam=14, sep=4)''')
rep('''("Imágenes", None, "los cortes histológicos se examinaron mediante un microscopio confocal de disco giratorio (Olympus IX81-DSU), "
             "manteniendo constantes los parámetros de adquisición de imágenes (intensidad de iluminación, tiempo de exposición y filtros de "
             "fluorescencia) para todas las muestras."),''',
    '''("Imágenes", None, "microscopio confocal de disco giratorio (Olympus IX81-DSU), con los mismos parámetros de adquisición en todas "
             "las muestras."),''')

# --- IHC stevia: dos diapositivas
viejo = entre('s = base("Neurogénesis: control y stevia"', 's = base("Neurogénesis hipocampal: conclusiones"')
nuevo = '''L_ST = ((AZUL, "Control"), (VERDE, "Stevia"))
s = base("Neurogénesis: control y stevia", "La stevia juvenil no cambia la proliferación, pero aumenta las neuronas inmaduras (DCX+).",
         "Neurogénesis", "En esta etapa quisimos saber qué sucede con la stevia. Se promediaron las 5 secciones de cada animal. La proliferación se midió "
         "con Ki67. Hay un solo grupo control, por eso es un ANOVA de una vía con tres grupos, y no de dos vías como con la sacarosa. "
         "A: Ki67, sin diferencias. B: DCX, la stevia juvenil tiene más células DCX+ que el control y que la stevia adulta; la adulta, igual al control.")
leyenda(s, 8.2, 2.1, L_ST)
linea(s, 8.2, 2.58, 12.63, 2.58, color=CLARO)
ene(s, "n = 6–7 animales por grupo", 8.2, 2.74)
for k, (f, t) in enumerate((("ihc_stevia4_ki67", "Ki67+: proliferación"), ("ihc_stevia4_dcx", "DCX+: neuronas inmaduras"))):
    x = 0.7 + k * 3.75
    texto(s, x, 2.1, 3.6, 0.4, [(chr(65 + k) + "  ", {"negrita": True}), (t, {})], 17)
    figura(s, f, x, 2.6, 3.6, 3.75)
apuntes(s, (("Proliferación (A)", None, "sin diferencias entre los grupos (p = 0,39)."),
            ("Neuronas inmaduras (B)", VERDE, "stevia juvenil > control (p = 0,002) y > stevia adulta (p = 0,0005)."),
            ("Stevia adulta", None, "igual al control (p = 0,80)."),
            ("En suma", None, "no cambia cuántas células se dividen, pero quedan más neuronas inmaduras.")), y=3.22)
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
for k, (f, t) in enumerate((("ihc_stevia4_area", "Área DCX+ en la capa granular (%)"), ("ihc_stevia4_dobles", "Ki67+ / DCX+ en la SGZ"))):
    x = 0.7 + k * 3.75
    texto(s, x, 2.1, 3.6, 0.4, [(chr(67 + k) + "  ", {"negrita": True}), (t, {})], 17)
    figura(s, f, x, 2.6, 3.6, 3.75)
apuntes(s, (("Área DCX+ (C)", VERDE, "stevia juvenil > control (p = 0,004): más prolongaciones y neuronas que migran."),
            ("Qué sugiere", None, "esas neuronas inmaduras están madurando y son funcionales."),
            ("Doble marca (D)", None, "sin diferencias (p = 0,38); son muy pocas células."),
            ("En suma", None, "la stevia actuaría en etapas posteriores a la proliferación.")), y=3.22)
pie(s, "ANOVA de una vía y Tukey. Media ± SEM; 5 secciones por animal. Área medida sin la SGZ.")

'''
rep(viejo, nuevo)

# --- Multivariado: cada dibujo sobre su columna
rep('figura(s, "metodos_ml", 0.7, 3.1, 11.9, 2.2)',
    'for i in range(3):\n    figura(s, "metodos_ml_%d" % (i + 1), 0.7 + i * 4.05, 3.1, 3.95, 2.2)')

# --- Perspectivas
rep('s = base("Lo que falta investigar", "Estos resultados abren preguntas que este trabajo no responde.", "Conclusiones",',
    's = base("Perspectivas", "Este trabajo abre nuevas preguntas para seguir investigando.", "Conclusiones",')
rep('''("La seguridad de la stevia como alternativa al azúcar, sobre todo durante el desarrollo, necesita una "
                                             "evaluación más profunda.", {"negrita": True})''',
    '''("Próximo paso: evaluar en profundidad la seguridad de la stevia como alternativa al azúcar, sobre todo durante "
                                             "el desarrollo.", {"negrita": True})''')
rep('El detalle está en la diapositiva de respaldo «Perspectivas».")', 'El detalle está en la diapositiva de respaldo «Perspectivas: detalle».")')
rep('s = base("Perspectivas", "", "Respaldo", "Lo que sigue a este trabajo.")', 's = base("Perspectivas: detalle", "", "Respaldo", "Lo que sigue a este trabajo.")')

# --- En síntesis sin "Muchas gracias"; diapositiva final aparte
rep('s = base("En síntesis", "La stevia no es equivalente al azúcar, pero tampoco es neutra.", "Conclusiones", "Dejar esta diapositiva en pantalla durante las preguntas.")',
    's = base("En síntesis", "La stevia no es equivalente al azúcar, pero tampoco es neutra.", "Conclusiones", "Cerrar con la frase de arriba.")')
viejo = entre('texto(s, 0.7, 6.2, 6, 0.6, "Muchas gracias", 32, fuente=SERIF)', "\n\n")
rep(viejo, '''s = prs.slides.add_slide(prs.slide_layouts[6])
N[0] += 1
texto(s, 0.9, 2.2, 11.5, 1.2, "Muchas gracias", 54, fuente=SERIF)
linea(s, 0.9, 3.55, 3.4, 3.55, grosor=1)
texto(s, 0.9, 3.8, 11.5, 0.7, "¿Preguntas?", 30, color=GRIS)
texto(s, 0.9, 5.45, 9, 0.7, "Dra. María Sol Kruse · Laboratorio de Neurobiología, IByME-CONICET", 16, color=GRIS)
s.shapes.add_picture(os.path.join(IMG, "logo_itba.png"), Inches(10.05), Inches(6.2), height=Inches(0.72))
s.shapes.add_picture(os.path.join(IMG, "logo_ibyme.png"), Inches(11.45), Inches(6.2), height=Inches(0.72))
s.notes_slide.notes_text_frame.text = "Agradecer y dejar esta diapositiva en pantalla durante las preguntas."''')

open(P, "w", encoding="utf-8").write(s)
print("listo")
