"""Correcciones de Sol sobre la presentación (PDF 'presentacion 261127', 27 nov. 2026). Se corre una sola vez sobre defensa.py."""
import os

RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defensa.py")
src = open(RUTA, encoding="utf-8").read()


def rep(viejo, nuevo, n=1):
    global src
    assert src.count(viejo) == n, (src.count(viejo), viejo[:90])
    src = src.replace(viejo, nuevo)


def cortar(desde, hasta, nuevo=""):
    """reemplaza el bloque que va desde `desde` (incluido) hasta `hasta` (excluido)"""
    global src
    i = src.index(desde)
    j = src.index(hasta, i)
    src = src[:i] + nuevo + src[j:]


# ---------------------------------------------------------------- 3: por qué la stevia (diapositiva nueva)
rep('''pie(s, "Fuente: Mordor Intelligence; Informes de Expertos.")
''', '''pie(s, "Fuente: Mordor Intelligence; Informes de Expertos.")

s = base("Por qué la stevia", "Entre los edulcorantes, es el que se percibe como más saludable. Y frente a la sacarosa, tiene propiedades opuestas.", "Problema",
         "Se eligió la stevia porque, dentro de los edulcorantes, es la que la gente percibe como más saludable: es de origen vegetal y se la "
         "considera natural. Frente a la sacarosa: casi no aporta calorías, es hipoglucemiante en lugar de hiperglucemiante, y se le describen "
         "propiedades antioxidantes y antiinflamatorias. Por eso se la propone como alternativa para personas con trastornos metabólicos.")
for j, (t, c) in enumerate((("Sacarosa", ROJO), ("Stevia", VERDE))):
    texto(s, 4.3 + j * 4.25, 2.2, 4.0, 0.5, [(t, {"negrita": True})], 24, color=c)
linea(s, 0.7, 2.75, 12.63, 2.75, grosor=1)
for i, (a, b, c) in enumerate((("Origen", "Azúcar refinado", "Hojas de una planta: se la percibe como natural"),
                               ("Calorías", "Aporta calorías", "Prácticamente sin calorías"),
                               ("Glucemia", "Hiperglucemiante", "Hipoglucemiante"),
                               ("Otras propiedades", "Consumo elevado asociado a inflamación y alteraciones metabólicas", "Antioxidante y antiinflamatoria"))):
    y = 2.87 + i * 0.85
    texto(s, 0.7, y, 3.5, 0.78, a, 22, fuente=SERIF, ancla=MSO_ANCHOR.MIDDLE)
    texto(s, 4.3, y, 4.0, 0.78, b, 19, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05)
    texto(s, 8.55, y, 4.08, 0.78, c, 19, ancla=MSO_ANCHOR.MIDDLE, interlinea=1.05)
    linea(s, 0.7, y + 0.81, 12.63, y + 0.81, color=CLARO)
pie(s, "Fuentes: Farhat et al., Nutrients, 2021; Chatsudthipong y Chatsudthipong, 2009; Anton et al., 2010; Prata et al., 2017.")
''')

# ---------------------------------------------------------------- 6: preguntas
rep('''s = base("Preguntas", "", "Problema", "La pregunta del trabajo tiene tres partes.")
renglones(s, (("¿La stevia deja efectos que persisten después de dejar de consumirla?", ""),
              ("¿Esos efectos se parecen a los de la sacarosa?", ""),
              ("¿Dependen de la edad en que se consumió: etapa juvenil o adultez?", "")), y=2.0, paso=1.15, tam=26, numerar=True)''',
    '''s = base("Preguntas", "", "Problema", "Las preguntas del trabajo.")
renglones(s, (("¿La stevia produce efectos que persisten después de dejar de consumirla?", ""),
              ("¿Reproduce las alteraciones de la sacarosa?", ""),
              ("¿Afecta al neurodesarrollo como la sacarosa?", ""),
              ("¿Sus efectos dependen de la edad en que se consumió: etapa juvenil o adultez?", "")), y=2.0, paso=1.1, tam=26, numerar=True)''')

# ---------------------------------------------------------------- 7: sin hipótesis al principio
cortar('s = base("Hipótesis", "", "Problema"', 's = base("Objetivos", "Evaluar')

# ---------------------------------------------------------------- 8: objetivos
rep("Cuantificar la memoria de reconocimiento", "Estudiar la memoria de reconocimiento")

# ---------------------------------------------------------------- diseño: el alojamiento y el CICUAL pasan al pie (se saca "Animales y grupos")
rep('''texto(s, 9.65, 5.66, 3.0, 1.3, "Nada se mide durante el consumo: todo lo que se observa es un efecto a largo plazo.", 16, fuente=SERIF, interlinea=1.12)
''', '''texto(s, 9.65, 5.66, 3.0, 1.3, "Nada se mide durante el consumo: todo lo que se observa es un efecto a largo plazo.", 16, fuente=SERIF, interlinea=1.12)
pie(s, "Ratas macho Sprague-Dawley, tres por caja. Protocolo aprobado por el CICUAL del IByME-CONICET (19/2025).")
''')

# ---------------------------------------------------------------- 10: las bebidas, con la decocción; 11, 12 y 13 afuera
PASOS = '''s = base("Las bebidas", "Sacarosa al 10% (p/v) y un extracto acuoso de hojas de stevia, preparado en el laboratorio, al 4% (v/v).", "Diseño",
         "La stevia no es un edulcorante comercial: es una decocción de hojas secas, preparada en el laboratorio, sin aditivos. "
         "Estos son los pasos. Las dos soluciones son dulces, pero solo la sacarosa aporta calorías.")
texto(s, 0.7, 2.15, 11.9, 0.4, [("Preparación del extracto de stevia", {"negrita": True})], 19)
for i, t in enumerate(("20 g de hojas secas en 1 L de agua; hervor de 10 min", "Reposo de 20 min y filtrado", "Nuevo hervor, de 45 a 50 min",
                       "Hasta reducir a 300 mL", "Alícuotas de 40 mL, llevadas a 1 L: 4% (v/v)")):
    x = 0.7 + i * 2.42
    s.shapes.add_picture(os.path.join(IMG, "decoccion_%d.jpg" % (i + 1)), Inches(x), Inches(2.65), width=Inches(2.26))
    texto(s, x, 4.0, 0.4, 0.4, str(i + 1), 20, fuente=SERIF, color=GRIS)
    texto(s, x + 0.35, 4.02, 1.91, 1.1, t, 16, interlinea=1.08)
    if i:
        linea(s, x - 0.14, 3.29, x - 0.04, 3.29, color=GRIS, flecha=True)
linea(s, 0.7, 5.3, 12.63, 5.3, color=CLARO)
for i, (c, a, b) in enumerate(((AZUL, "Control", "agua + agua"), (ROJO, "Sacarosa", "agua + sacarosa al 10% (p/v)"),
                               (VERDE, "Stevia", "agua + extracto al 4% (v/v)"))):
    x = 0.7 + i * 4.0
    texto(s, x, 5.45, 3.9, 0.8, [(a + "\\n", {"tam": 21, "fuente": SERIF, "color": c}), (b, {"tam": 17, "color": GRIS})], 21, interlinea=1.1)
pie(s, "Hojas secas de Caña Dulce (San Ignacio, Misiones). Fotos: Laboratorio de Neurobiología, IByME-CONICET.")

s = base("El extracto de stevia: composición", "Glucósidos de esteviol por HPLC; fenoles, flavonoides y taninos por espectrofotometría; actividad antioxidante por DPPH.", "Diseño",
         "El extracto está caracterizado químicamente. Además de los glucósidos de esteviol, que dan el dulzor, tiene fenoles y flavonoides con "
         "actividad antioxidante. Por eso los efectos no se pueden atribuir solo a los glucósidos.")
for i, (a, b) in enumerate((("Esteviósido", "3,80 ± 0,29 mg/mL"), ("Rebaudiósido A", "1,47 ± 0,10 mg/mL"), ("Rebaudiósido C", "0,25 ± 0,02 mg/mL"),
                            ("Glucósidos de esteviol totales", "5,52 ± 0,42 mg/mL"), ("Fenoles", "2,99 ± 0,38 mg GAE/mL"), ("Flavonoides", "1,49 ± 0,17 mg QE/mL"),
                            ("Taninos", "1,73 ± 0,11 mg GAE/mL"), ("Actividad antioxidante (DPPH), IC50", "14,04 ± 0,56 µg/mL"))):
    y = 2.15 + i * 0.5
    texto(s, 0.7, y, 6.0, 0.45, [(a, {"negrita": i == 3})], 21, fuente=SERIF)
    texto(s, 7.0, y + 0.03, 5.6, 0.45, [(b, {"negrita": i == 3})], 20, mayus=False)
    linea(s, 0.7, y + 0.45, 12.63, y + 0.45, color=CLARO)
pie(s, "Extracto sin diluir; media ± SEM, n = 3. Laboratorio Central de la FCEQyN, Universidad Nacional de Misiones. La bebida es este extracto al 4% (v/v).")

'''
cortar('s = base("Las bebidas", "Dos botellas por caja', '# =============================================================== 3. consumo', PASOS)

# ---------------------------------------------------------------- consumo: arranca con el video de preferencia
rep('''# =============================================================== 3. consumo
''', '''# =============================================================== 3. consumo
s = base("Prefieren lo dulce", "Con dos botellas en la caja, los animales eligen beber la solución endulzada.", "Consumo",
         "Antes de los números, esto: los animales van a la botella endulzada. Con eso entramos a los resultados de consumo.")
s.shapes.add_movie(os.path.join(AQUI, "videos", "preferencia.mp4"), Inches(0.7), Inches(2.0), Inches(2.6), Inches(4.6),
                   poster_frame_image=os.path.join(IMG, "preferencia_poster.png"), mime_type="video/mp4")
apuntes(s, (("Dos botellas", None, "en cada caja: agua y, según el grupo, la solución endulzada, con acceso libre."),
            ("Registro", None, "volumen consumido de cada botella, por caja, en relación con el peso de los animales (mL por gramo por día)."),
            ("Lo que sigue", None, "cuánto tomó cada grupo y qué dosis recibió.")), x=3.9, y=2.2, w=8.7, tam=20, sep=16)
pie(s, "Video: Laboratorio de Neurobiología, IByME-CONICET.")

''')

# ---------------------------------------------------------------- 15: dosis
rep('''resultado("Dosis según la edad", "En relación con su peso, los juveniles consumieron más del doble que los adultos.", "Consumo", "consumo_promedio",
          (("Sacarosa", ROJO, "los juveniles consumieron 2,4 veces más que los adultos."),
           ("Stevia", VERDE, "los juveniles consumieron 2,8 veces más."),
           ("Qué implica", None, "Al comparar las dos edades, la dosis recibida no fue la misma.")),''',
    '''resultado("Dosis según la edad", "La dosis que reciben los animales juveniles es aproximadamente el doble que la de los adultos.", "Consumo", "consumo_promedio",
          (("Cómo leer el gráfico", None, "cada barra es la media ± SEM; cada par compara juvenil y adulto con la misma bebida."),
           ("Sacarosa", ROJO, "los juveniles consumieron 2,4 veces más por gramo de peso."),
           ("Stevia", VERDE, "los juveniles consumieron 2,8 veces más.")),''')
rep('''notas_orador="Cada par de barras compara juvenil y adulto dentro de una misma bebida.")''',
    '''notas_orador="Cómo leer los gráficos que siguen: barras con la media ± SEM, juveniles y adultos, un color por tratamiento. ANOVA de dos vías "
          "(edad, tratamiento e interacción) y comparaciones de Tukey en los corchetes. Todo en GraphPad Prism 11.1.0. Acá: la dosis de los juveniles "
          "es aproximadamente el doble que la de los adultos.")''')

# ---------------------------------------------------------------- 16: preferencia
rep('''resultado("Preferencia", "La mayor dosis de los juveniles no se debe a una mayor preferencia por lo dulce.", "Consumo", "preferencia",''',
    '''resultado("Preferencia", "En porcentaje, la preferencia fue la misma en las dos edades; lo que fue mayor en los juveniles es el consumo por gramo de peso.", "Consumo", "preferencia",''')
rep('''("Edad", None, "sin efecto (p = 0,57): toman más por su edad, no porque les guste más.")),''',
    '''("Edad", None, "sin efecto (p = 0,57).")),''')

# ---------------------------------------------------------------- 17: aclarar que 54 g es por kg de peso
rep('''pie(s, "Referencias: EFSA, 2010; OMS, 2015. Para la sacarosa se tomó un adulto de 70 kg, sin escalar entre especies.")''',
    '''pie(s, "Por kg de peso corporal: 54 g/kg por día equivalen a unos 5 g de sacarosa por día en una rata de 100 g. "
       "Referencias: EFSA, 2010; OMS, 2015. Para la sacarosa se tomó un adulto de 70 kg, sin escalar entre especies.")''')

# ---------------------------------------------------------------- 19: open field, qué se midió
rep('''         "Open field", "Arena de 75 por 75 centímetros, 5 minutos por animal. El piso se divide en tres zonas concéntricas. La distancia total sirve "
         "de control: si un grupo se mueve menos, entra menos a todas partes.")''',
    '''         "Open field", "Arena de 75 por 75 centímetros, 5 minutos por animal. El piso se divide en tres zonas concéntricas. En cada zona se miden "
         "las entradas, el tiempo y la distancia recorrida. Si la locomoción difiriera entre grupos, todo se normalizaría a porcentaje; acá no hizo falta.")''')
rep('''            ("Cómo se lee", None, "más entradas y más distancia en las zonas 1 y 2 = menos conducta tipo ansiosa."),
            ("Control", None, "distancia total recorrida, para descartar diferencias de locomoción.")), x=7.0, y=2.25, w=5.6)''',
    '''            ("Qué se midió", None, "número de entradas, tiempo y distancia recorrida en cada zona."),
            ("Locomoción", None, "si la distancia total difiriera entre grupos, las medidas se normalizarían a porcentaje. Acá no hizo falta.")), x=7.0, y=2.25, w=5.6)''')

# ---------------------------------------------------------------- 21 a 26: todos los resultados del open field en una diapositiva
OF_TODO = '''s = base(OF + [(": resultados", {})], "", "Open field",
         "Todo el open field junto. Fila de arriba: distancia total, igual en los seis grupos (tratamiento p = 0,41; edad p = 0,58), así que lo que sigue no "
         "es locomoción. Entradas y distancia en las zonas 1+2 y zonas visitadas: la stevia sube en las dos edades (control vs. stevia p < 0,0001 en "
         "entradas); la sacarosa baja solo en juveniles. Fila de abajo: zona 1 sola, con el mismo sentido pero más débil, y el rearing: en juveniles lo "
         "reducen los dos endulzantes (p < 0,0001); en adultos, solo la stevia (tiempo, p < 0,05).")
leyenda(s, 8.35, 0.62)
PANELES = (("of_dist_total", "Distancia total"), ("of_entradas12", "Entradas a las zonas 1+2"), ("of_dist12", "Distancia en las zonas 1+2"),
           ("of_zonas_visitadas", "Zonas visitadas"), ("of_entradas1", "Entradas a la zona 1"), ("of_dist1", "Distancia en la zona 1"),
           ("of_rearing_n", "Rearing: número"), ("of_rearing_t", "Rearing: tiempo"))
for k, (f, t) in enumerate(PANELES):
    x, y = 0.7 + (k % 4) * 3.0, 1.35 + (k // 4) * 2.85
    texto(s, x, y, 2.9, 0.3, [(chr(65 + k) + "  ", {"negrita": True}), (t, {"cursiva": t.startswith("Rearing")})], 15)
    figura(s, f, x, y + 0.32, 2.9, 2.45)
pie(s, "Media ± SEM; n = 7–17 por grupo. ANOVA de dos vías (edad × tratamiento); Tukey: * p < 0,05; ** p < 0,01; *** p < 0,001; **** p < 0,0001.")
'''
cortar('resultado(OF + [(": locomoción", {})]', 's = base(OF + [(": en conjunto", {})]', OF_TODO)

# ---------------------------------------------------------------- 47 a 49: neurogénesis en una diapositiva, y la de stevia
IHC_TODO = '''s = base("Neurogénesis: control y sacarosa", "La sacarosa redujo la proliferación y los neuroblastos que todavía se dividen, en las dos edades; el total de DCX+ no cambió.",
         "Neurogénesis", "A: PCNA, menos células en proliferación con sacarosa en las dos edades (p = 0,0004 en ambas). B: DCX, sin efectos "
         "(tratamiento p = 0,33). C: doble marca, menos neuroblastos en proliferación (juvenil p < 0,0001; adulto p = 0,0005): el mismo patrón que el "
         "déficit en la s-SLR, en las dos edades.")
leyenda(s, 8.35, 0.62, L2)
for k, (f, t) in enumerate((("ihc_pcna", "PCNA+: proliferación"), ("ihc_dcx", "DCX+: neuronas inmaduras"), ("ihc_pcna_dcx", "PCNA+ / DCX+: neuroblastos en división"))):
    x = 0.7 + k * 4.0
    texto(s, x, 2.15, 3.9, 0.35, [(chr(65 + k) + "  ", {"negrita": True}), (t, {})], 17)
    figura(s, f, x, 2.55, 3.9, 3.75)
pie(s, "Tratamiento: PCNA F(1, 77) = 17,98; p < 0,0001. DCX p = 0,33. PCNA+/DCX+ F(1, 76) = 38,35; p < 0,0001. " + P_IHC)

s = base("Neurogénesis: control y stevia", "PENDIENTE: gráficos y ANOVA de Sol.", "Neurogénesis",
         "Pendiente: completar con los resultados de control vs. stevia que mande Sol.")
caja(s, 0.7, 2.2, 11.93, 4.1, borde=CLARO, grosor=1.5)
texto(s, 0.7, 2.2, 11.93, 4.1, "Acá van los gráficos de PCNA (o Ki67) y DCX, control vs. stevia, con su ANOVA.", 22, color=GRIS,
      alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE)

'''
cortar('resultado("Proliferación (PCNA)"', '# =========================================================== 8. multivariado', IHC_TODO)

# ---------------------------------------------------------------- 60: limitaciones
rep('''renglones(s, (("En la inmunocitoquímica, cada corte se tomó como un valor.", "Cinco cortes de cuatro animales por grupo: los cortes de un mismo animal no son independientes"),
              ("Falta el grupo stevia en la inmunocitoquímica.", "La cuantificación está en curso"),
              ("Los datos provienen de cohortes de distintos años, analizadas en conjunto.", ""),
              ("Solo se estudiaron machos, con dosis por encima de la ingesta diaria admisible.", ""),
              ("El análisis multivariado se hizo solo con la SLR.", "Es la única prueba con todas las medidas de cada animal")),
          y=1.85, paso=0.98, tam=23, tam2=17)''',
    '''renglones(s, (("En la inmunocitoquímica del grupo stevia, falta analizar el grupo control adulto.", ""),
              ("Falta estudiarlo en hembras.", ""),
              ("Sería interesante estudiar dosis que no superen la ingesta diaria recomendable.", ""),
              ("El análisis multivariado se hizo solo con la SLR.", "Es la única prueba con todas las medidas de cada animal")),
          y=2.0, paso=1.1, tam=24, tam2=17)''')
rep('("Evaluar hembras a largo plazo", ""), ("Probar dosis cercanas a la ingesta diaria admisible", ""),',
    '("Evaluar hembras a largo plazo", ""), ("Probar dosis que no superen la ingesta diaria recomendable", ""),')

# ---------------------------------------------------------------- respaldo: la composición y el open field ya están en la charla
cortar('s = base("Composición del extracto de stevia"', 'resultado("SLR: tasa de exploración"')
cortar('s = base(OF + [(": zona 1 y zonas visitadas", {})], "", "Respaldo")', 'resultado("SLR: diferencias entre grupos"')

open(RUTA, "w", encoding="utf-8").write(src)
print("ok")
