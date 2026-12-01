"""Lectura de las imágenes Olympus cellSens (.vsi + _nombre_/stack1/frame_t_0.ets).

Cada imagen es de 1024 x 1024 px, uint16, sin compresión, un mosaico por canal:
C0 = DAPI (UV-DSU), C1 = DCX (RFP-DSU), C2 = PCNA (CY5-DSU). Verificado con Bio-Formats (Fiji).
"""
import os, struct, csv
import numpy as np

BASE = r"C:/Users/Thiago/tesis-pfc/IHC MELANIE"
TODAS = os.path.join(BASE, "todas")


def leer(nombre):
    """nombre = '20260818_001' -> array (C, Y, X) uint16"""
    fn = os.path.join(TODAS, "_%s_" % nombre, "stack1", "frame_t_0.ets")
    f = open(fn, "rb").read()
    magic, hs, ver, nd, addoff, addsize, res, used, nused, res2 = struct.unpack("<4sIIIQIIQII", f[:48])
    v = struct.unpack("<4sIIIIIIIII", f[addoff:addoff + 40])
    assert v[2] == 4 and v[5] == 0, v  # uint16, sin compresión
    tx, ty = v[7], v[8]
    tiles = {}
    p = used
    for i in range(nused):
        coords = struct.unpack("<" + "I" * nd, f[p + 4:p + 4 + 4 * nd])
        off, nb = struct.unpack("<QI", f[p + 4 + 4 * nd:p + 16 + 4 * nd])
        p += 4 + 4 * nd + 16
        tiles[coords] = np.frombuffer(f[off:off + nb], dtype="<u2").reshape(ty, tx)
    nc = max(k[4] for k in tiles) + 1
    return np.stack([tiles[(0, 0, 0, 0, c, 0)] for c in range(nc)])


def px_um():
    """{nombre: tamaño de píxel en µm} leído por Bio-Formats"""
    d = {}
    for row in csv.reader(open(os.path.join(BASE, "tif", "metadatos.tsv"), encoding="utf-8"), delimiter="\t"):
        if row[1] == "0":
            d[row[0].replace(".vsi", "")] = float(row[6])
    return d


def animales():
    """{carpeta: [nombres]} según 'Carpetas ordenadas'"""
    d = {}
    co = os.path.join(BASE, "Carpetas ordenadas")
    for a in sorted(os.listdir(co)):
        d[a] = sorted(x.replace(".vsi", "") for x in os.listdir(os.path.join(co, a)) if x.endswith(".vsi"))
    return d
