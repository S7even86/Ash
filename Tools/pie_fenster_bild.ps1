# Bildschirmfoto eines Play-Fensters (PIE „… Preview …“) als PNG, samt Oberfläche. HighResShot und „Shot showui“ nehmen im Play-Fenster
# keine Slate-Oberfläche mit (10.11.), darum hier über Windows: erstes Fenster des Editors, dessen Titel das Suchwort enthält.
# Fenstertitel im Play: „Ash Preview [NetMode: …]“ → Suchwort NetMode (Preview passte auch auf die Claude-App). Zeichnet per PrintWindow (auch verdeckt);
# der Aufrufer darf nicht auf das Skript warten (Popen), sonst Verklemmung mit dem Editor-Thread. Aufruf: powershell -NoProfile -ExecutionPolicy Bypass -File Tools/pie_fenster_bild.ps1 <ziel.png> [Suchwort=NetMode]
param([Parameter(Mandatory=$true)][string]$Ziel, [string]$Suchwort = "NetMode")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text;
public class W32 {
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr l);
  public delegate bool EnumWindowsProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
}
"@
$treffer = [IntPtr]::Zero
$cb = [W32+EnumWindowsProc]{ param($h, $l)
  if (-not [W32]::IsWindowVisible($h)) { return $true }
  $sb = New-Object System.Text.StringBuilder 512; [void][W32]::GetWindowText($h, $sb, 512)
  if ($sb.ToString() -like "*$Suchwort*") { $script:treffer = $h; return $false }
  return $true }
[void][W32]::EnumWindows($cb, [IntPtr]::Zero)
if ($treffer -eq [IntPtr]::Zero) { Write-Output "KEIN-FENSTER $Suchwort"; exit 2 }
$r = New-Object W32+RECT; [void][W32]::GetClientRect($treffer, [ref]$r)
$p = New-Object W32+POINT; $p.X = 0; $p.Y = 0; [void][W32]::ClientToScreen($treffer, [ref]$p)
$w = $r.R - $r.L; $h = $r.B - $r.T
if ($w -lt 10 -or $h -lt 10) { Write-Output "FENSTER-LEER"; exit 3 }
# PrintWindow mit PW_RENDERFULLCONTENT zeichnet das Fenster auch verdeckt (DWM-Inhalt). Der Aufrufer darf dabei NICHT auf uns warten
# (Popen ohne Warten), sonst Verklemmung mit dem Editor-Thread, der die Fensternachricht beantworten muss (10.11.).
$wr = New-Object W32+RECT; [void][W32]::GetWindowRect($treffer, [ref]$wr)
$fw = $wr.R - $wr.L; $fh = $wr.B - $wr.T
$ganz = New-Object System.Drawing.Bitmap $fw, $fh
$gg = [System.Drawing.Graphics]::FromImage($ganz)
$hdc = $gg.GetHdc()
$ok = [W32]::PrintWindow($treffer, $hdc, 2)
$gg.ReleaseHdc($hdc)
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
if ($ok) { $g.DrawImage($ganz, 0, 0, (New-Object System.Drawing.Rectangle ($p.X - $wr.L), ($p.Y - $wr.T), $w, $h), [System.Drawing.GraphicsUnit]::Pixel); $art = "PrintWindow" }
else { $g.CopyFromScreen($p.X, $p.Y, 0, 0, $bmp.Size); $art = "Bildschirm" }
$gg.Dispose(); $ganz.Dispose()
$dir = Split-Path -Parent $Ziel; if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
$bmp.Save($Ziel, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Output "BILD $Ziel ${w}x${h} $art"
