# Vergleichsblatt aus mehreren Bildern (für Entscheidungen mit Bildvergleich).
# Aufruf: powershell -NoProfile -File Tools\contact_sheet.ps1 -Out <ziel.png> -Columns 3 -Images a.png,b.png,... -Labels "A","B",...
param(
    [Parameter(Mandatory = $true)][string]$Out,
    [Parameter(Mandatory = $true)][string[]]$Images,
    [string[]]$Labels = @(),
    [int]$Columns = 3,
    [int]$CellWidth = 760
)
Add-Type -AssemblyName System.Drawing
$first = [System.Drawing.Image]::FromFile((Resolve-Path $Images[0]))
$cellH = [int]($CellWidth * $first.Height / $first.Width)
$first.Dispose()
$labelH = 44
$rows = [int][Math]::Ceiling($Images.Count / $Columns)
$sheet = New-Object System.Drawing.Bitmap ($Columns * $CellWidth), ($rows * ($cellH + $labelH))
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.Clear([System.Drawing.Color]::FromArgb(24, 26, 24))
$font = New-Object System.Drawing.Font "Segoe UI", 18, ([System.Drawing.FontStyle]::Bold)
$brush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(235, 235, 225))
for ($i = 0; $i -lt $Images.Count; $i++) {
    $img = [System.Drawing.Image]::FromFile((Resolve-Path $Images[$i]))
    $x = ($i % $Columns) * $CellWidth
    $y = [int][Math]::Floor($i / $Columns) * ($cellH + $labelH)
    $g.DrawImage($img, $x, $y + $labelH, $CellWidth, $cellH)
    $img.Dispose()
    if ($i -lt $Labels.Count) { $g.DrawString($Labels[$i], $font, $brush, ($x + 10), ($y + 6)) }
}
$g.Dispose()
$dir = Split-Path -Parent $Out
if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
$sheet.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$sheet.Dispose()
Write-Output "Blatt gespeichert: $Out"
