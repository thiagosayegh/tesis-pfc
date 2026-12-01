"""Control independiente del Excel final: recalcula cada número por otro camino y lo compara.
1. Área: píxeles de la máscara guardada × 0,65² (no usa medir.py).
2. DCX Mean y Background: desde los bytes crudos del .ets con la máscara y el rectángulo de fondo (no usa Fiji).
3. Fórmulas del Excel (por mm², MFI, promedios por animal) recalculadas con pandas sobre los valores que Excel calculó.
4. Selección: 5 imágenes por animal (o las que haya), sin bandas de CA3, labios con nombre.
5. Comparación con la versión anterior del Excel.
"""
import os, sys, csv, json
import numpy as np, pandas as pd
from PIL import Image
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ets import leer
import datos_sol as D

RES = D.RES
ok = True


def chk(nombre, cond, detalle=""):
    global ok
    ok &= bool(cond)
    print(("OK   " if cond else "FALLA") + " " + nombre + ("  " + str(detalle) if detalle else ""))


f = pd.DataFrame(D.filas())
cuad = {(r[0], r[1]): tuple(map(int, r[2:])) for r in csv.reader(open(os.path.join(RES, "fiji", "mascaras", "cuadrados.csv")))}

# 1 y 2: área, media y fondo desde los datos crudos
da, dm, db = [], [], []
cache = {}
for r in f.itertuples():
    g = D.mascara(r.imagen, r.k, "gclsola"); d = g   # ROI = capa granular sin la zona subgranular (pedido de Sol)
    if r.imagen not in cache:
        cache = {r.imagen: leer(r.imagen)[2].astype(float)}
    c2 = cache[r.imagen]
    x, y, w, h = cuad[(r.imagen, r.k)]
    da.append(abs(g.sum() * 0.65 * 0.65 - r.area)); dm.append(abs(c2[d].mean() - r.mean)); db.append(abs(c2[y:y + h, x:x + w].mean() - r.bg))
chk("área ROI = píxeles de la máscara × 0,65² (%d labios)" % len(f), max(da) < 0.01, "dif. máx %.4f µm²" % max(da))
chk("DCX Mean de Fiji = media de los píxeles crudos en la ROI", max(dm) < 0.01, "dif. máx %.4f" % max(dm))
chk("Background de Fiji = media de los píxeles crudos en el rectángulo", max(db) < 0.01, "dif. máx %.4f" % max(db))

# 3: valores calculados por Excel
wb = load_workbook(D.OUT, data_only=True)
ws = wb["Por imagen"]
x = pd.DataFrame([[c.value for c in row] for row in ws.iter_rows(min_row=2)], columns=[c.value for c in ws[1]])
chk("filas del Excel = labios", len(x) == len(f), len(x))
chk("PCNA+ cells/mm² = n / área × 10⁶", np.allclose(x["PCNA+ cells/mm²"], x["PCNA+ cells"] / x["Area ROI (µm²)"] * 1e6))
chk("DCX+ cells/mm² = n / área × 10⁶", np.allclose(x["DCX+ cells/mm²"], x["DCX+ cells"] / x["Area ROI (µm²)"] * 1e6))
chk("Corrected DCX MFI = DCX Mean − Background", np.allclose(x["Corrected DCX MFI"], x["DCX Mean"] - x["Background"]))
chk("sin celdas vacías ni errores en 'Por imagen'", not x.isna().any().any())
ws2 = wb["Promedio por animal"]
a = pd.DataFrame([[c.value for c in row] for row in ws2.iter_rows(min_row=2)], columns=[c.value for c in ws2[1]])
p = x.groupby(["Animal", "Labio"]).mean(numeric_only=True)
mal = 0
for r in a.itertuples(index=False):
    r = dict(zip(a.columns, r))
    if r["Imágenes"]:
        for v in ["Area ROI (µm²)", "PCNA+ cells/mm²", "DCX+ cells/mm²", "DCX Area Fraction (%)", "DCX Mean", "Background", "Corrected DCX MFI"]:
            mal += not np.isclose(r[v], p.loc[(r["Animal"], r["Labio"]), v])
chk("promedios por animal y labio = promedio de sus filas", mal == 0)
chk("la suma de 'Imágenes' por animal = filas", a["Imágenes"].sum() == len(x))

# 4: selección
n_im = x.groupby("Animal").Imagen.nunique()
print("imágenes por animal:", n_im.to_dict())
chk("ningún animal con más de 5 imágenes", (n_im <= 5).all())
chk("labios: solo 'inferior' o 'superior'", set(x.Labio) <= {"inferior", "superior"}, x.Labio.value_counts().to_dict())
chk("ninguna imagen con dos labios del mismo nombre", not x.duplicated(["Imagen", "Labio"]).any())
chk("ninguna banda de CA3 en el Excel", not any((r.imagen, r.k) in D.CA3 for r in f.itertuples()))

# 5: la ROI nueva está dentro de la anterior (capa granular + subgranular) y los conteos no la superan
sv = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sol_v2.csv"))
dentro = all(not (D.mascara(r.imagen, r.k, "gclsola") & ~D.mascara(r.imagen, r.k, "gcl")).any() for r in f.itertuples())
chk("la ROI capa granular está dentro de la ROI anterior", dentro)
chk("DCX+ en capa granular <= DCX+ en capa granular + subgranular", (sv.dcx_gclsola <= sv.dcx_roi_anterior).all())
print("\nRESULTADO:", "TODO OK" if ok else "HAY FALLAS")
