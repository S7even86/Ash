# Holt den Unreal Editor in den Vordergrund. Im Hintergrund drosselt der Editor auf wenige Bilder pro Sekunde
# ("Use Less CPU when in Background") – Zeit- und FPS-Messungen in Play sind dann wertlos.
# Aufruf: powershell -NoProfile -File Tools\editor_foreground.ps1     Ausgabe: "VORDERGRUND UnrealEditor" oder Fehlertext
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class AshWin {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
}
'@
$p = Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -notlike "*AshLager*" } | Select-Object -First 1   # nie den Lager-Editor (05.10.)
if (-not $p) { Write-Output "KEIN EDITOR-FENSTER"; exit 1 }
$h = $p.MainWindowHandle
if ([AshWin]::IsIconic($h)) { [AshWin]::ShowWindow($h, 3) | Out-Null }   # 3 = maximiert (9 würde das Fenster verkleinern)
$fg = [AshWin]::GetForegroundWindow()
$fgPid = 0
$fgThread = [AshWin]::GetWindowThreadProcessId($fg, [ref]$fgPid)
$me = [AshWin]::GetCurrentThreadId()
[AshWin]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [AshWin]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)   # Alt antippen: erlaubt den Fensterwechsel
[AshWin]::AttachThreadInput($me, $fgThread, $true) | Out-Null
[AshWin]::SetForegroundWindow($h) | Out-Null
[AshWin]::AttachThreadInput($me, $fgThread, $false) | Out-Null
Start-Sleep -Milliseconds 400
$nowPid = 0
[AshWin]::GetWindowThreadProcessId([AshWin]::GetForegroundWindow(), [ref]$nowPid) | Out-Null
if ($nowPid -eq $p.Id) { Write-Output "VORDERGRUND UnrealEditor" } else { Write-Output "NICHT IM VORDERGRUND (aktiv: $((Get-Process -Id $nowPid).ProcessName))"; exit 1 }
