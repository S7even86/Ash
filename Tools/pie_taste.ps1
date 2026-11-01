# Drückt eine echte Taste im Play-Fenster des Gasts (Koop-Prüfungen: Python-Aufrufe von Netz-Ereignissen laufen nur am Ort,
# echte Tasten gehen den Spiel-Weg). Aufruf: powershell -NoProfile -File Tools\pie_taste.ps1 -Taste E [-Fenster "*Client*"]
# Ausgabe: "TASTE <Taste> -> <Fenstertitel>" oder "KEIN FENSTER <Muster>" (Fensterliste: Tools\editor_windows.ps1)
param([string]$Taste = "E", [string]$Fenster = "*Client*")
Add-Type @'
using System; using System.Runtime.InteropServices;
public class AshTaste {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
    [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint mapType);
}
'@
$l = & "G:\Game\Tools\editor_windows.ps1" | Where-Object { ($_ -split "\|")[1] -like $Fenster } | Select-Object -First 1
if (-not $l) { "KEIN FENSTER $Fenster"; exit 1 }
$h = [IntPtr][int64]($l -split "\|")[0]
[void][AshTaste]::SetForegroundWindow($h); Start-Sleep -Milliseconds 250
$vk = @{ E = 0x45; Y = 0x59; TAB = 0x09; ESC = 0x1B }[$Taste.ToUpper()]
$sc = [byte][AshTaste]::MapVirtualKey($vk, 0)
[AshTaste]::keybd_event($vk, $sc, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 120
[AshTaste]::keybd_event($vk, $sc, 2, [UIntPtr]::Zero)
"TASTE $Taste -> $(($l -split '\|')[1])"
