# Exporta la presentación a PDF y cada diapositiva a vista/dNN.png (PowerPoint por COM)
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$pptx = Join-Path $aqui "Defensa PFC - Thiago Sayegh.pptx"
$pdf = Join-Path $aqui "Defensa PFC - Thiago Sayegh.pdf"
$vista = Join-Path $aqui "vista"
New-Item -ItemType Directory -Force $vista | Out-Null
Get-ChildItem $vista -Filter "d*.png" | Remove-Item
$pp = New-Object -ComObject PowerPoint.Application
$p = $pp.Presentations.Open($pptx, $true, $false, $false)
foreach ($s in $p.Slides) { $s.Export((Join-Path $vista ("d{0:D2}.png" -f $s.SlideIndex)), "PNG", 1600, 900) }
$p.SaveAs($pdf, 32)
$p.Close()
"ok"
