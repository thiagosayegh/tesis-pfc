// Medición de DCX en Fiji solo en la capa granular por encima de la zona subgranular (pedido de Sol, 19 nov. 2026):
// ROI = GCL a más de 20 µm del borde que da al hilus.
// Medición de DCX en Fiji, siguiendo el "Protocolo de cuantificación en Fiji".
// Para cada imagen: Plugins > EvidentViewer > Viewer (lector oficial de Olympus) -> Split Channels -> canal DCX (C3).
// Para cada labio se carga su ROI (máscara GCL + SGZ + ML) en el ROI Manager y se mide con Analyze > Measure:
//   1) ROI sobre la imagen cruda (Area, Mean gray value, IntDen, Min, Max)
//   2) fondo: rectángulo de 40 µm al lado del labio, sin señal (Mean gray value background)
//   3) solo los píxeles DCX+ de la ROI (media de la señal positiva)
//   4) ROI después de Process > Subtract Background (rolling ball de 50 px = 32 µm): media e IntDen sobre el fondo local
//   5) % de área DCX+ con un umbral automático de Fiji (Triangle) sobre la imagen con el fondo restado
// Uso: argumento "carpeta_vsi|carpeta_mascaras|archivo_salida.csv|img1,img2,..."
args = split(getArgument(), "|");
dirVsi = args[0]; dirM = args[1]; salida = args[2]; imgs = split(args[3], ",");
setBatchMode(true);
run("Set Measurements...", "area mean integrated min area_fraction display redirect=None decimal=3");
run("Clear Results");
if (File.exists(salida)) File.delete(salida);
File.append("imagen,labio,medida,area_um2,mean,intden,min,max,pct_area", salida);
// rectángulos de fondo (imagen, labio, x, y, ancho, alto)
lineas = split(File.openAsString(dirM + "/cuadrados.csv"), "\n");
for (i = 0; i < imgs.length; i++) {
    n = imgs[i];
    run("Viewer", "open=[" + dirVsi + "/" + n + ".vsi]");   // plugin Evident (Olympus) Viewer 2.6.3
    rename("img");
    run("Split Channels");
    selectWindow("C3-img"); rename("DCX");
    run("Duplicate...", "title=DCX_rb");
    run("Subtract Background...", "rolling=50");
    for (k = 1; k <= 3; k++) {
        f = dirM + "/" + n + "_L" + k + "_gclsola.tif";
        if (!File.exists(f)) continue;
        // ROI del labio: capa granular por encima de la SGZ
        open(f); rename("m"); setThreshold(255, 255); run("Create Selection"); roiManager("reset"); roiManager("Add"); close("m");
        // % de área DCX+ con el mismo umbral automático (Triangle) sobre la imagen con Subtract Background
        selectWindow("DCX_rb"); run("Select None"); setAutoThreshold("Triangle dark");
        roiManager("select", 0); anotar(salida, n, k, "GCLsola_restafondo");
        resetThreshold();
        // Mean gray value de DCX en la misma ROI (imagen cruda), por si se quiere la MFI sobre la capa granular
        selectWindow("DCX"); roiManager("select", 0); anotar(salida, n, k, "GCLsola");
    }
    close("*");
}

function anotar(salida, n, k, tipo) {
    // Analyze > Measure con las mediciones de "Set Measurements", escritas en una línea del CSV
    List.setMeasurements();
    File.append(n + "," + k + "," + tipo + "," + List.getValue("Area") + "," + List.getValue("Mean") + "," + List.getValue("IntDen") + "," + List.getValue("Min") + "," + List.getValue("Max") + "," + List.getValue("%Area"), salida);
}
