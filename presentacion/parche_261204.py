# Cambios del 4 dic. 2026 (pedido de Thiago tras la revisión como jurado). Se corre una vez sobre defensa.py.
#   - se saca "Discusión general: efectos a largo plazo" (repetía Conclusiones y En síntesis)
#   - "Composición del extracto" y "Clustering jerárquico" pasan al respaldo (una frase en "Las bebidas" y en el mapa del PCA)
#   - "Qué hace cada método" se junta con "Análisis multivariado"
#   - esquema de la SLR más grande (img/slr_esquema_grande.png) y fotos de IHC más grandes (img/ihc_fotos_grande.png)
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(AQUI, "defensa.py")
s = open(P, encoding="utf-8").read()


def bloque(ini, fin):
    """texto desde la línea que empieza con `ini` hasta justo antes de la que empieza con `fin`"""
    i = s.index(ini)
    j = s.index(fin, i + len(ini))
    return s[i:j]


# 1) discusión general (dominios)
b = bloque('s = base("Discusión general: efectos a largo plazo', 's = base("Discusión general: la etapa juvenil"')
s = s.replace(b, "")

# 2) composición del extracto -> respaldo; frase en "Las bebidas"
comp = bloque('s = base("El extracto de stevia: composición"', "# =============================================================== 3. consumo")
s = s.replace(comp, "")
comp = comp.replace('"Diseño",\n         "El extracto está caracterizado', '"Respaldo",\n         "El extracto está caracterizado')
assert '"Respaldo"' in comp
old = 'pie(s, "Hojas secas de Caña Dulce (San Ignacio, Misiones). Fotos: Laboratorio de Neurobiología, IByME-CONICET.")'
new = ('texto(s, 0.7, 5.55, 11.9, 0.7, [("Extracto caracterizado químicamente: ", {"negrita": True}), '
       '("5,5 mg/mL de glucósidos de esteviol, además de fenoles y flavonoides con actividad antioxidante.", {})], 18)\n' + old)
assert old in s
s = s.replace(old, new)

# 3) clustering -> respaldo; una frase en el mapa del PCA
clus = bloque('resultado("Clustering jerárquico", "Sin conocer', 'resultado("Random Forest", "Un clasificador')
s = s.replace(clus, "")
clus = clus.replace('\n          "Multivariado", "ml_clusters",', '\n          "Respaldo", "ml_clusters",')
assert '"Respaldo", "ml_clusters"' in clus
old = '"la adulta explora más, pero discrimina igual que el control.")'
new = ('"la adulta explora más, pero discrimina igual que el control. El clustering, en cambio, no separa a los animales por tratamiento: '
       'los efectos son sutiles (diapositiva de respaldo).")')
assert s.count(old) == 1
s = s.replace(old, new)

# 4) "Qué hace cada método" dentro de "Análisis multivariado"
viejo = bloque('s = base("Análisis multivariado", "¿Es posible', 'resultado("PCA: dos dimensiones"')
nuevo = '''s = base("Análisis multivariado", "¿Es posible identificar el grupo experimental al que pertenece cada animal a partir de su perfil neurobiológico?", "Multivariado",
         "Este es el aporte de bioingeniería. Se hizo con la SLR, que es la prueba con todas las medidas de cada animal: 117 animales y 5 medidas. "
         "PCA: junta las medidas que varían juntas en pocos ejes. Clustering: arma grupos por parecido, sin saber el tratamiento. "
         "Random Forest: aprende con unos animales y adivina el grupo de otros que nunca vio; si acierta más que el azar, las medidas llevan información del tratamiento.")
texto(s, 0.7, 2.05, 11.9, 0.5, [("117 animales  ×  5 medidas de la SLR", {"fuente": SERIF, "tam": 26}),
                                ("    exploración de A1, A2 y A3 el día 1, exploración total el día 2 e índice de discriminación", {"tam": 16, "color": GRIS})], 26)
figura(s, "metodos_ml", 0.7, 2.75, 11.9, 2.5)
for i, it in enumerate((("PCA", None, "¿En cuántas dimensiones se resumen las cinco medidas?"),
                        ("Clustering jerárquico", None, "¿Los animales se agrupan solos según su tratamiento?"),
                        ("Random Forest", None, "¿Se puede predecir el grupo de un animal que el modelo no vio?"))):
    apuntes(s, (it,), x=0.7 + i * 4.05, y=5.35, w=3.75, tam=17)

'''
s = s.replace(viejo, nuevo)

# 5) esquema de la SLR más grande: sin la columna de texto (queda en las notas), con la idea arriba
viejo = bloque('figura(s, "slr_esquema_sol", 0.7, 1.35, 7.5, 4.1)', 'resultado("SLR: fase de muestreo"')
nuevo = '''figura(s, "slr_esquema_grande", 0.7, 1.95, 11.93, 3.95)
texto(s, 0.7, 6.05, 3.4, 0.6, "Índice de discriminación  =", 19, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
texto(s, 4.15, 5.8, 4.2, 0.4, "T posición nueva − T posición familiar", 16, fuente=SERIF, alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM)
linea(s, 4.15, 6.33, 8.3, 6.33, grosor=1)
texto(s, 4.15, 6.39, 4.2, 0.4, "T posición nueva + T posición familiar", 16, fuente=SERIF, alin=PP_ALIGN.CENTER)
texto(s, 8.6, 6.1, 4.0, 0.5, "T: tiempo de exploración", 15, color=GRIS, ancla=MSO_ANCHOR.MIDDLE)

'''
s = s.replace(viejo, nuevo)
old = 's = base("Prueba de reconocimiento espontáneo de posición (SLR)", "", "SLR",'
new = ('s = base("Prueba de reconocimiento espontáneo de posición (SLR)", "Evalúa la separación de patrones espaciales: distinguir dos lugares '
       'parecidos, una función del giro dentado.", "SLR",')
assert old in s
s = s.replace(old, new)

# 6) fotos de IHC más grandes: la grilla sin rótulos ocupa todo el alto; rótulos y apuntes como texto
viejo = bloque('figura(s, "ihc_fotos", 0.7, 2.0, 8.0, 4.7)', 's = base("Neurogénesis: control y sacarosa"')
nuevo = '''from PIL import Image as _Im
_iw, _ih = _Im.open(os.path.join(IMG, "ihc_fotos_grande.png")).size
_h = 4.55; _w = _iw * _h / _ih; _x = 1.25; _y = 2.15
s.shapes.add_picture(os.path.join(IMG, "ihc_fotos_grande.png"), Inches(_x), Inches(_y), height=Inches(_h))
for i, t in enumerate(("Control juvenil", "Sacarosa juvenil", "Control adulto", "Sacarosa adulto")):
    texto(s, _x + i * _w / 4, _y - 0.4, _w / 4, 0.35, [(t, {"negrita": True})], 16, alin=PP_ALIGN.CENTER, mayus=False)
for j, t in enumerate(("PCNA", "DCX")):
    texto(s, 0.55, _y + j * _h / 2 + _h / 4 - 0.2, 0.65, 0.4, [(t, {"negrita": True})], 16, alin=PP_ALIGN.CENTER, mayus=False)
apuntes(s, (("Flechas", None, "células PCNA+ / DCX+."), ("Círculos", None, "ampliación de la zona marcada."),
            ("Escala", None, "barra de 100 µm; objetivo de 20×.")), x=_x + _w + 0.3, y=2.2, w=12.63 - (_x + _w + 0.3))

'''
s = s.replace(viejo, nuevo)

# 7) respaldo: composición y clustering, al final
old = 'SALIDA = os.path.join(AQUI, "Defensa PFC - Thiago Sayegh.pptx")'
s = s.replace(old, comp + "\n" + clus + "\n" + old)

open(P, "w", encoding="utf-8").write(s)
print("listo")
