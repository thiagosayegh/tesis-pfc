// Prueba: abrir un .vsi con el plugin Evident (Olympus) Viewer y ver qué devuelve
setBatchMode(true);
path = getArgument();
run("Viewer", "open=[" + path + "]");
n = nImages;
print("imagenes abiertas: " + n);
for (i = 1; i <= n; i++) {
    selectImage(i);
    getDimensions(w, h, c, z, t);
    getPixelSize(unit, pw, ph);
    print(getTitle() + "  " + w + "x" + h + "  canales " + c + "  z " + z + "  bits " + bitDepth() + "  pixel " + pw + " " + unit);
    for (k = 1; k <= c; k++) {
        Stack.setChannel(k);
        getStatistics(area, mean, min, max);
        print("  canal " + k + ": mean " + mean + "  min " + min + "  max " + max);
    }
}
