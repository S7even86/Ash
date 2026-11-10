# Setzt die Innenfläche (Client-Bereich) des PIE-Fensters „NetMode: Client 1“ auf Breite×Höhe (Überwacher 10.11.: Band bei 1280×720 und 2560×1440).
# Aufruf: powershell -ExecutionPolicy Bypass -File Tools/pie_fenster_groesse.ps1 1280 720
param([int]$Breite = 1280, [int]$Hoehe = 720, [string]$Titel = "NetMode")
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class AshWin {
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr lParam);
  public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr hWnd, StringBuilder text, int count);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static IntPtr Finde(string teil) {
    IntPtr gefunden = IntPtr.Zero;
    EnumWindows((h, l) => { var sb = new StringBuilder(256); GetWindowText(h, sb, 256);
      if (IsWindowVisible(h) && sb.ToString().Contains(teil)) { gefunden = h; return false; } return true; }, IntPtr.Zero);
    return gefunden;
  }
}
"@
$h = [AshWin]::Finde($Titel)
if ($h -eq [IntPtr]::Zero) { Write-Output "FENSTER-GROESSE FEHLT: kein Fenster mit '$Titel'"; exit 1 }
$w = New-Object AshWin+RECT; $c = New-Object AshWin+RECT
[AshWin]::GetWindowRect($h, [ref]$w) | Out-Null
[AshWin]::GetClientRect($h, [ref]$c) | Out-Null
$randX = ($w.R - $w.L) - ($c.R - $c.L)
$randY = ($w.B - $w.T) - ($c.B - $c.T)
[AshWin]::SetWindowPos($h, [IntPtr]::Zero, 0, 0, $Breite + $randX, $Hoehe + $randY, 0x0014) | Out-Null   # SWP_NOZORDER | SWP_NOACTIVATE, Position bleibt
Start-Sleep -Milliseconds 300
[AshWin]::GetClientRect($h, [ref]$c) | Out-Null
Write-Output ("FENSTER-GROESSE {0}x{1}" -f ($c.R - $c.L), ($c.B - $c.T))
