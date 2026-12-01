"""Análisis pedidos por Sol (30 nov. 2026). ANOVA de una vía (control, stevia juvenil, stevia adulta) + Tukey,
con el promedio por animal: cada labio se promedia sobre las imágenes y después se promedian los dos labios.
1) MFI corregida de DCX en la capa granular sola (versión final), con los valores negativos en 0
   ("no hay señal por arriba del fondo").
2) y 3) Ki67+, DCX+ y doble positivas en la ROI del recuento de Sol y solo en la SGZ (de sgz_dobles.csv)."""
import os, sys, csv
import numpy as np
import openpyxl
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.dirname(AQUI)
ORDEN = ("Control", "Stevia juvenil", "Stevia adulta")


def grupo(a):
    return "Control" if a.startswith("C") else ("Stevia adulta" if a.startswith("Adultos") else "Stevia juvenil")


def por_animal(filas, valor):
    """filas: dicts con animal, labio y el valor; promedio por animal y labio, después por animal"""
    al = {}
    for f in filas:
        v = valor(f)
        if v is not None:
            al.setdefault((f["animal"], f["labio"]), []).append(v)
    an = {}
    for (a, _), v in al.items():
        an.setdefault(a, []).append(np.mean(v))
    # como en el análisis de Sol: promedio de los dos labios; queda afuera el animal sin uno de los labios (C3R2)
    return {g: np.array([np.mean(v) for a, v in an.items() if grupo(a) == g and len(v) == 2]) for g in ORDEN}


def anova(titulo, d, dec=1):
    F, p = stats.f_oneway(*d.values()) if all(v.std() > 0 for v in d.values()) or True else (np.nan, np.nan)
    gl2 = sum(len(v) for v in d.values()) - 3
    print(f"\n== {titulo}: F(2, {gl2}) = {F:.2f}; p = {p:.4f}")
    for g, v in d.items():
        print(f"  {g}: n = {len(v)}, media = {v.mean():.{dec}f}, SEM = {v.std(ddof=1) / np.sqrt(len(v)):.{dec}f}, "
              f"animales en 0 = {(v == 0).sum()}")
    y = np.concatenate(list(d.values())); gr = np.concatenate([[g] * len(v) for g, v in d.items()])
    t = pairwise_tukeyhsd(y, gr)
    for r in t.summary().data[1:]:
        print(f"  Tukey {r[0]} vs {r[1]}: p = {r[3]:.4f}")
    res = np.concatenate([v - v.mean() for v in d.values()])
    print(f"  Shapiro-Wilk p = {stats.shapiro(res).pvalue:.3f}; Brown-Forsythe p = "
          f"{stats.levene(*d.values(), center='median').pvalue:.3f}; Kruskal-Wallis p = {stats.kruskal(*d.values()).pvalue:.4f}")


if __name__ == "__main__":
    # 1) MFI corregida con los negativos en 0 (versión final: capa granular sola)
    ws = openpyxl.load_workbook(os.path.join(RES, "IHC stevia - datos.xlsx"), data_only=True)["Por imagen"]
    enc = [c.value for c in ws[1]]
    filas = [dict(zip(enc, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    for f in filas:
        f["animal"], f["labio"] = f["Animal"], f["Labio"]
        f["mfi"] = f["DCX Mean"] - f["Background"]
    neg = sum(f["mfi"] < 0 for f in filas)
    print(f"MFI corregida negativa en {neg} de {len(filas)} labios")
    anova("MFI corregida, negativos = 0", por_animal(filas, lambda f: max(f["mfi"], 0.0)))
    anova("MFI corregida, sin cambiar los negativos (lo que se mandó antes)", por_animal(filas, lambda f: f["mfi"]))

    # 2) y 3) recuentos
    p = os.path.join(AQUI, "sgz_dobles.csv")
    if os.path.exists(p):
        filas = list(csv.DictReader(open(p, encoding="utf-8")))
        # nombre del labio (inferior / superior) de la versión que analizó Sol: misma imagen y misma área de la ROI
        ws = openpyxl.load_workbook(os.path.join(RES, "versiones anteriores", "IHC stevia - datos (capa granular + subgranular).xlsx"),
                                    data_only=True)["Por imagen"]
        nombre = [(r[1].replace(".vsi", ""), r[3], r[2]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
        for f in filas:
            c = [lb for im, ar, lb in nombre if im == f["imagen"] and abs(ar - float(f["area_roi_um2"])) < 2]
            assert len(c) == 1, f
            f["labio"] = c[0]
        for zona, nom in (("roi", "zona del recuento de Sol (GCL + SGZ)"), ("sgz", "solo SGZ")):
            for var, t in (("ki67", "Ki67+"), ("dcx", "DCX+"), ("dobles", "Ki67+/DCX+")):
                anova(f"{t} por mm², {nom}",
                      por_animal(filas, lambda f: int(f[f"{var}_{zona}"]) / float(f[f"area_{zona}_um2"]) * 1e6
                                 if float(f[f"area_{zona}_um2"]) > 0 else None))
            anova(f"Ki67+/DCX+ por imagen y labio (número), {nom}", por_animal(filas, lambda f: int(f[f"dobles_{zona}"])), dec=2)
            anova(f"% de las DCX+ que son Ki67+, {nom}",
                  por_animal(filas, lambda f: 100 * int(f[f"dobles_{zona}"]) / int(f[f"dcx_{zona}"]) if int(f[f"dcx_{zona}"]) else None), dec=2)
        tot = {z: {v: sum(int(f[f"{v}_{z}"]) for f in filas) for v in ("ki67", "dcx", "dobles")} for z in ("roi", "sgz")}
        print("\nTotales (todas las imágenes):", tot)
