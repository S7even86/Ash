# Eingaben und Bilder fuer das Standalone-Fenster (-game): -Cmd click|key|shot|wait  -A <Argumente>
# click: "x,y" relativ zum Bild (ed60_shot-Bild), key: SendKeys-Text (z. B. "{ENTER}", "{DOWN}", "q"), shot: Dateiname
param([string]$Cmd, [string]$A = "", [string]$Title = "")
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L,T,R,B; } }
"@
if ($Title) { $h = (Get-Process UnrealEditor | Where-Object { $_.MainWindowTitle -like "*$Title*" } | Select -First 1).MainWindowHandle }
else { $p = Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object { $_.CommandLine -like '*-game*' } | Select -First 1
if (-not $p) { "kein Standalone"; exit 1 }
$h = (Get-Process -Id $p.ProcessId).MainWindowHandle }
if (-not $h) { "kein Fenster"; exit 1 }
$r = New-Object W+RECT; [void][W]::GetWindowRect($h, [ref]$r)
switch ($Cmd) {
 "click" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300
   $xy = $A.Split(","); $x = $r.L + [int]$xy[0]; $y = $r.T + [int]$xy[1]
   [void][W]::SetCursorPos($x-3, $y); Start-Sleep -Milliseconds 100; [void][W]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 150
   [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 80; [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero); "klick $x,$y" }
 "move" { [void][W]::SetForegroundWindow($h); $xy = $A.Split(","); [void][W]::SetCursorPos($r.L+[int]$xy[0], $r.T+[int]$xy[1]); "move" }
 "key" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300; [System.Windows.Forms.SendKeys]::SendWait($A); "taste $A" }
 "shot" { $w = $r.R-$r.L; $hh = $r.B-$r.T; $bmp = New-Object System.Drawing.Bitmap $w,$hh
   $g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc(); [void][W]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc); $g.Dispose()
   $bmp.Save("H:/ASH/Saved/qa/ui60/$A.png", [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose(); "bild $A" }
}
