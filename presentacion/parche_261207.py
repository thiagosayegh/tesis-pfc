# Ayudas de memoria (7 dic. 2026, pedido de Thiago): rótulos cortos en las diapositivas 9, 14, 22, 23, 28, 29, 33, 39 y 50
# (numeración de la versión de 50). Se corre una vez sobre defensa.py; el mapa del PCA (41) se cambia en figuras_ml_simple.py.
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(AQUI, "defensa.py")
s = open(P, encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)


# 9 · Diseño: la clave del diseño, debajo del tramo de solo agua de los juveniles
rep('s.shapes.add_picture(os.path.join(IMG, "botellas_control.png"), Inches(0.75), Inches(3.82), height=Inches(0.78))',
    's.shapes.add_picture(os.path.join(IMG, "botellas_control.png"), Inches(0.75), Inches(3.82), height=Inches(0.78))\n'
    'texto(s, XM, 4.12, X1 - XM, 0.35, "→ se mide lo que persiste", 16, color=GRIS, alin=PP_ALIGN.CENTER)')

# 14 · Preferencia: la idea escrita
rep('resultado("Preferencia", "El índice de preferencia no varió entre las edades."',
    'resultado("Preferencia", "Los juveniles no toman más por preferencia, sino por su edad."')

# 22 · NOR: qué significa la tasa
rep('texto(s, 3.4, 6.14, 3.7, 0.4, "tiempo en el nuevo + tiempo en el familiar", 14, fuente=SERIF, alin=PP_ALIGN.CENTER)',
    'texto(s, 3.4, 6.14, 3.7, 0.4, "tiempo en el nuevo + tiempo en el familiar", 14, fuente=SERIF, alin=PP_ALIGN.CENTER)\n'
    'texto(s, 0.7, 6.6, 6.4, 0.35, "0,5 = no distingue  ·  > 0,5 = reconoce el nuevo", 16, color=GRIS, mayus=False)')

# 23 y 29 · fases de muestreo: el argumento
rep('(("Tratamiento", None, "sin efecto (p = 0,96)."), ("Edad", None, "los juveniles exploraron más que los adultos (p < 0,0001).")),',
    '(("Tratamiento", None, "sin efecto (p = 0,96)."), ("Edad", None, "los juveniles exploraron más que los adultos (p < 0,0001)."),\n'
    '           ("Control de la prueba", None, "exploran igual → la diferencia posterior es de memoria.")),')
rep('("Adultos", None, "la stevia exploró más que el control (p = 0,003); la sacarosa, igual (p = 0,99).")),',
    '("Adultos", None, "la stevia exploró más que el control (p = 0,003); la sacarosa, igual (p = 0,99)."),\n'
    '           ("Control de la prueba", None, "exploran igual o más → la diferencia posterior es de memoria.")),')

# 28 · SLR: qué significa el índice
rep('texto(s, 8.6, 6.1, 4.0, 0.5, "T: tiempo de exploración", 15, color=GRIS, ancla=MSO_ANCHOR.MIDDLE)',
    'texto(s, 8.6, 5.9, 4.03, 0.9, [("0 = no distingue  ·  > 0 = reconoce el cambio", {"color": GRIS, "tam": 16}),\n'
    '                               ("\\nT: tiempo de exploración", {"color": GRIS, "tam": 14})], 16, ancla=MSO_ANCHOR.MIDDLE, mayus=False)')

# 33 · giro dentado: las dos ideas, como frase de arriba
rep('s = base("Neurogénesis en el giro dentado (GD) hipocampal", "", "Neurogénesis",',
    's = base("Neurogénesis en el giro dentado (GD) hipocampal", "Puerta de entrada del hipocampo: ahí nacen neuronas nuevas durante toda la vida.", '
    '"Neurogénesis",')
rep('figura(s, "gd_neurogenesis_sol", 0.7, 1.45, 11.93, 4.0)', 'figura(s, "gd_neurogenesis_sol", 0.7, 1.8, 11.93, 3.75)')

# 39 · multivariado: qué hace cada método, en el rótulo
rep('''for i, it in enumerate((("PCA", None, "¿En cuántas dimensiones se resumen las cinco medidas?"),
                        ("Clustering jerárquico", None, "¿Los animales se agrupan solos según su tratamiento?"),
                        ("Random Forest", None, "¿Se puede predecir el grupo de un animal que el modelo no vio?"))):''',
    '''for i, it in enumerate((("PCA: resume", None, "¿En cuántas dimensiones se resumen las cinco medidas?"),
                        ("Clustering: agrupa sin saber el grupo", None, "¿Los animales se agrupan solos según su tratamiento?"),
                        ("Random Forest: aprende y predice", None, "¿Se puede predecir el grupo de un animal que el modelo no vio?"))):''')

# 50 · En síntesis: la frase final arriba de la tabla
viejo = s[s.index('s = base("En síntesis", "", "Conclusiones"'):s.index('texto(s, 0.7, 6.1, 6, 0.6, "Muchas gracias"')]
nuevo = (viejo.replace('s = base("En síntesis", "", "Conclusiones"',
                       's = base("En síntesis", "La stevia no es equivalente al azúcar, pero tampoco es neutra.", "Conclusiones"')
         .replace("texto(s, 4.3 + j * 4.25, 1.55, 4.0, 0.5,", "texto(s, 4.3 + j * 4.25, 1.85, 4.0, 0.5,")
         .replace("linea(s, 0.7, 2.1, 12.63, 2.1, grosor=1)", "linea(s, 0.7, 2.4, 12.63, 2.4, grosor=1)")
         .replace("y = 2.22 + i * 0.92", "y = 2.48 + i * 0.86")
         .replace("texto(s, 0.7, y, 3.5, 0.85, a,", "texto(s, 0.7, y, 3.5, 0.8, a,")
         .replace("texto(s, 4.3, y, 4.0, 0.85, b,", "texto(s, 4.3, y, 4.0, 0.8, b,")
         .replace("texto(s, 8.55, y, 4.08, 0.85, c,", "texto(s, 8.55, y, 4.08, 0.8, c,")
         .replace("linea(s, 0.7, y + 0.88, 12.63, y + 0.88, color=CLARO)", "linea(s, 0.7, y + 0.83, 12.63, y + 0.83, color=CLARO)"))
assert nuevo != viejo
s = s.replace(viejo, nuevo)
rep('texto(s, 0.7, 6.1, 6, 0.6, "Muchas gracias", 32, fuente=SERIF)', 'texto(s, 0.7, 6.2, 6, 0.6, "Muchas gracias", 32, fuente=SERIF)')
rep('texto(s, 6.6, 6.2, 6.03, 0.6, "Dra. María Sol Kruse', 'texto(s, 6.6, 6.3, 6.03, 0.6, "Dra. María Sol Kruse')

open(P, "w", encoding="utf-8").write(s)

# 41 · mapa del PCA: leyenda de símbolos más grande
F = os.path.join(AQUI, "figuras_ml_simple.py")
f = open(F, encoding="utf-8").read()
for a, b in (('ax.scatter([], [], s=90, marker="o", color="white", edgecolor="black", label="Juvenil")',
              'ax.scatter([], [], s=150, marker="o", color="white", edgecolor="black", label="juvenil")'),
             ('ax.scatter([], [], s=90, marker="^", color="white", edgecolor="black", label="Adulto")',
              'ax.scatter([], [], s=150, marker="^", color="white", edgecolor="black", label="adulto")'),
             ('ax.legend(loc="upper left", frameon=False, fontsize=12.5, handletextpad=0.3)',
              'ax.legend(loc="upper left", frameon=False, fontsize=16, handletextpad=0.3, labelspacing=0.3)')):
    assert f.count(a) == 1, a
    f = f.replace(a, b)
open(F, "w", encoding="utf-8").write(f)
print("listo")
