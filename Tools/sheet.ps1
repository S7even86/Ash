# Setzt Bilder zu einem Raster zusammen (Vergleichsbogen): sheet.ps1 -Out <datei.jpg> -Cols 3 -Width 480 <bilder...>
param([string]$Out, [int]$Cols = 3, [int]$Width = 480, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Files)
Add-Type -AssemblyName System.Drawing
$first = [System.Drawing.Image]::FromFile($Files[0]); $h = [int]($first.Height * $Width / $first.Width); $first.Dispose()
$rows = [math]::Ceiling($Files.Count / $Cols)
$bmp = New-Object System.Drawing.Bitmap ($Cols * $Width), ($rows * ($h + 22))
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::Black)
$font = New-Object System.Drawing.Font "Segoe UI", 10
for ($i = 0; $i -lt $Files.Count; $i++) {
  $img = [System.Drawing.Image]::FromFile($Files[$i])
  $x = ($i % $Cols) * $Width; $y = [math]::Floor($i / $Cols) * ($h + 22)
  $g.DrawImage($img, $x, $y + 22, $Width, $h)
  $g.DrawString(("{0}: {1}" -f ($i + 1), [System.IO.Path]::GetFileNameWithoutExtension($Files[$i])), $font, [System.Drawing.Brushes]::White, $x + 4, $y + 2)
  $img.Dispose()
}
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Jpeg); $g.Dispose(); $bmp.Dispose()
Write-Output $Out
