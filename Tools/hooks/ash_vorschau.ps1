# Vorschaubild für die Ash-Leiste: PNG verkleinern und als JPEG speichern (Windows-Bordmittel).
# Aufruf: powershell -NoProfile -File ash_vorschau.ps1 -Quelle <png> -Ziel <jpg> [-Breite 320]
param([string]$Quelle, [string]$Ziel, [int]$Breite = 320)
Add-Type -AssemblyName System.Drawing
$bild = [System.Drawing.Image]::FromFile($Quelle)
try {
  $hoehe = [Math]::Max(1, [int][Math]::Round($bild.Height * $Breite / $bild.Width))
  $klein = New-Object System.Drawing.Bitmap $Breite, $hoehe
  $g = [System.Drawing.Graphics]::FromImage($klein)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.DrawImage($bild, 0, 0, $Breite, $hoehe)
  $g.Dispose()
  $klein.Save($Ziel, [System.Drawing.Imaging.ImageFormat]::Jpeg)
  $klein.Dispose()
} finally {
  $bild.Dispose()
}
