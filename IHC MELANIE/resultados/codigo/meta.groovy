// Lee metadatos de los .vsi con Bio-Formats y exporta cada imagen a TIFF (un archivo por imagen, 3 canales)
import loci.formats.ImageReader
import loci.formats.MetadataTools
import loci.plugins.BF
import loci.plugins.in.ImporterOptions
import ij.IJ
import java.io.File

def dir = new File("C:/Users/Thiago/tesis-pfc/IHC MELANIE/todas")
def outDir = new File("C:/Users/Thiago/tesis-pfc/IHC MELANIE/tif")
outDir.mkdirs()
def only = System.getProperty("solo")
def out = new File(outDir, "metadatos.tsv")
def w = new PrintWriter(new FileWriter(out, true))
dir.listFiles().findAll { it.name.endsWith(".vsi") }.sort { it.name }.each { f ->
    if (only != null && !f.name.contains(only)) return
    def r = new ImageReader()
    def meta = MetadataTools.createOMEXMLMetadata()
    r.setMetadataStore(meta)
    r.setId(f.absolutePath)
    def ns = r.getSeriesCount()
    for (int s = 0; s < ns; s++) {
        r.setSeries(s)
        def px = meta.getPixelsPhysicalSizeX(s)
        def chans = (0..<r.getSizeC()).collect { c ->
            try { meta.getChannelName(s, c) + "/" + meta.getChannelEmissionWavelength(s, c) + "/" + meta.getChannelExcitationWavelength(s, c) } catch (e) { "?" } }
        w.println([f.name, s, r.getSizeX(), r.getSizeY(), r.getSizeC(), r.getSizeZ(), px?.value(), px?.unit()?.getSymbol(), chans.join(";"), r.getPixelType()].join("\t"))
    }
    r.close()
    if (System.getProperty("exportar") != null) {
        def o = new ImporterOptions()
        o.setId(f.absolutePath); o.setSeriesOn(0, true)
        def imps = BF.openImagePlus(o)
        IJ.saveAsTiff(imps[0], new File(outDir, f.name.replace(".vsi", ".tif")).absolutePath)
        imps[0].close()
    }
}
w.close()
println "listo"
