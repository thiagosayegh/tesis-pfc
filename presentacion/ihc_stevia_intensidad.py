# Pregunta de Sol (28 nov. 2026): ¿hay diferencias en la intensidad de DCX (MFI corregida) entre control, stevia juvenil y stevia adulta?
# Misma lógica que ihc_stevia.py: promedio de los dos labios por animal, ANOVA de una vía + Tukey.
# Datos: hoja "Promedio por animal" de "IHC stevia -Thiago.xlsx" (una fila por animal y labio).
import sys
import numpy as np
import openpyxl
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

ws = openpyxl.load_workbook(sys.argv[1], data_only=True)["Promedio por animal"]
enc = [c.value for c in ws[1]]
filas = [dict(zip(enc, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
NOMBRE = {"Control": "Control", "Juveniles": "Stevia juvenil", "Adultos": "Stevia adulta"}
for f in filas:
    f["Grupo"] = NOMBRE[f["Grupo"]]
ORDEN = ("Control", "Stevia juvenil", "Stevia adulta")
for col in ("Corrected DCX MFI", "DCX Mean", "Background", "DCX Area Fraction (%)", "DCX+ cells/mm²", "PCNA+ cells/mm²"):
    por_animal = {}
    for f in filas:
        if f[col] is None:
            continue
        por_animal.setdefault((f["Grupo"], f["Animal"]), []).append(f[col])
    d = {g: np.array([np.mean(v) for (gg, _), v in por_animal.items() if gg == g]) for g in ORDEN}
    F, p = stats.f_oneway(*d.values())
    gl2 = sum(len(v) for v in d.values()) - 3
    print(f"\n== {col}: F(2, {gl2}) = {F:.2f}; p = {p:.4f}")
    for g, v in d.items():
        print(f"  {g}: n = {len(v)}, media = {v.mean():.2f}, SEM = {v.std(ddof=1) / np.sqrt(len(v)):.2f}, negativos = {(v < 0).sum()}")
    y = np.concatenate(list(d.values()))
    gr = np.concatenate([[g] * len(v) for g, v in d.items()])
    print(pairwise_tukeyhsd(y, gr))
    res = np.concatenate([v - v.mean() for v in d.values()])
    print(f"  Shapiro-Wilk p = {stats.shapiro(res).pvalue:.3f}; Brown-Forsythe p = {stats.levene(*d.values(), center='median').pvalue:.3f}; "
          f"Kruskal-Wallis p = {stats.kruskal(*d.values()).pvalue:.4f}")
