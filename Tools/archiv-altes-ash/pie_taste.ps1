# Drückt eine echte Taste im Play-Fenster des Gasts (Koop-Prüfungen: Python-Aufrufe von Netz-Ereignissen laufen nur am Ort,
# echte Tasten gehen den Spiel-Weg). Aufruf: powershell -NoProfile -File Tools\pie_taste.ps1 -Taste E [-Fenster "*Client*"]
# Ausgabe: "TASTE <Taste> -> <Fenstertitel>", "NICHT IM VORDERGRUND ..." oder "KEIN FENSTER <Muster>" (Fensterliste: Tools\editor_windows.ps1)
# 02.11.: Ohne Benutzer am Rechner verweigert Windows SetForegroundWindow, die Taste landete dann im Wirts-Fenster: Alt antippen und Eingabe anhängen wie Tools\editor_foreground.ps1.
param([string]$Taste = "E", [string]$Fenster = "*Client*")
Add-Type @'
using System; using System.Runtime.InteropServices;
public class AshTaste {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
    [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint mapType);
}
'@
$l = & "G:\Game\Tools\editor_windows.ps1" | Where-Object { ($_ -split "\|")[1] -like $Fenster } | Select-Object -First 1
if (-not $l) { "KEIN FENSTER $Fenster"; exit 1 }
$h = [IntPtr][int64]($l -split "\|")[0]
if ([AshTaste]::GetForegroundWindow() -ne $h) {   # nur beim Fensterwechsel: Alt im schon aktiven Gast-Fenster öffnet das Fenstermenü und schluckt die nächste Taste
    $fgPid = 0
    $fgThread = [AshTaste]::GetWindowThreadProcessId([AshTaste]::GetForegroundWindow(), [ref]$fgPid)
    $me = [AshTaste]::GetCurrentThreadId()
    [AshTaste]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [AshTaste]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
    [void][AshTaste]::AttachThreadInput($me, $fgThread, $true)
    [void][AshTaste]::SetForegroundWindow($h)
    [void][AshTaste]::AttachThreadInput($me, $fgThread, $false)
    Start-Sleep -Milliseconds 250
    if ([AshTaste]::GetForegroundWindow() -ne $h) { "NICHT IM VORDERGRUND $(($l -split '\|')[1])" }
}
$vk = @{ E = 0x45; Y = 0x59; TAB = 0x09; ESC = 0x1B }[$Taste.ToUpper()]
$sc = [byte][AshTaste]::MapVirtualKey($vk, 0)
[AshTaste]::keybd_event($vk, $sc, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 120
[AshTaste]::keybd_event($vk, $sc, 2, [UIntPtr]::Zero)
"TASTE $Taste -> $(($l -split '\|')[1])"
