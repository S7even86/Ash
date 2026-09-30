# Verkleinert PNG-Fotos (Vergleichsbilder) auf eine Breite und speichert sie als JPG.
#   thumbs.ps1 -Out <ordner> [-Width 960] <dateien...>
#   thumbs.ps1 -Out <ordner> [-Width 960] -Latest 3     (die 3 neuesten Fotos aus Ash/Saved/Screenshots/WindowsEditor)
param([string]$Out, [int]$Width = 960, [int]$Latest = 0, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Files)
Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Force $Out | Out-Null
if ($Latest -gt 0) {
  $Files = Get-ChildItem 'G:\Game\Ash\Saved\Screenshots\WindowsEditor\*.png' | Sort-Object LastWriteTime -Descending |
    Select-Object -First $Latest | Sort-Object LastWriteTime | ForEach-Object { $_.FullName }
}
foreach ($f in $Files) {
  $img = [System.Drawing.Image]::FromFile($f)
  $h = [int]($img.Height * $Width / $img.Width)
  $bmp = New-Object System.Drawing.Bitmap $Width, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.DrawImage($img, 0, 0, $Width, $h)
  $name = [System.IO.Path]::GetFileNameWithoutExtension($f) + ".jpg"
  $bmp.Save((Join-Path $Out $name), [System.Drawing.Imaging.ImageFormat]::Jpeg)
  $g.Dispose(); $bmp.Dispose(); $img.Dispose()
  Write-Output (Join-Path $Out $name)
}
