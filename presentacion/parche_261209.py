# Pedido de Sol (9 dic. 2026, por Thiago): extracto (10), subtítulo del consumo (12) y dosis con valores de referencia (13).
# Numeración de la versión de 52 diapositivas. Se corre una vez sobre defensa.py.
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(AQUI, "defensa.py")
s = open(P, encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)


# 10 · Las bebidas: la frase del extracto, con la redacción de Sol
rep('[("Extracto caracterizado químicamente: ", {"negrita": True}), ("5,5 mg/mL de glucósidos de esteviol, además de fenoles y flavonoides con actividad antioxidante.", {})], 18)',
    '[("El extracto acuoso de ", {"negrita": True}), ("Stevia rebaudiana", {"negrita": True, "cursiva": True}), (" es rico en glucósidos de esteviol, principalmente esteviósido y rebaudiósido A, '
    'contiene compuestos fenólicos, entre ellos flavonoides y taninos, y presenta una elevada actividad antioxidante.", {})], 18)')

# 12 · Consumo durante el tratamiento: subtítulo
rep('"Los animales expuestos a sacarosa la consumieron en gran cantidad durante todo el período."',
    '"Los animales prefirieron las bebidas endulzadas por sobre el agua."')

# 13 · Dosis según la edad: dosis de los animales y valores de referencia
rep('''          (("Sacarosa", ROJO, "2,4 veces más en juveniles. En una persona equivale a 12 veces (juvenil) y 5 veces (adulto) el máximo de azúcares libres que recomienda la OMS."),
           ("Stevia", VERDE, "2,8 veces más en juveniles. En una persona equivale a 0,8 veces (juvenil) y 0,3 veces (adulto) la ingesta diaria admisible (IDA).")),''',
    '''          (("Sacarosa", ROJO, "54 g/kg por día (juvenil) y 23 (adulto). Supera el máximo recomendado: en una persona, 12 veces (juvenil) y 5 veces (adulto)."),
           ("Stevia", VERDE, "20 mg/kg por día de esteviol (juvenil) y 7 (adulto). No supera la IDA: en una persona, 0,8 veces (juvenil) y 0,3 veces (adulto)."),
           ("Valores de referencia", None, "Azúcares libres (OMS): menos del 10% de la energía, unos 50 g por día (0,7 g/kg). "
            "IDA de la stevia (EFSA): 4 mg de esteviol/kg por día.")),''')
open(P, "w", encoding="utf-8").write(s)
print("ok")
