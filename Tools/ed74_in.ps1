# Eingaben und Bilder fuer das Standalone-Fenster (-game): -Cmd click|key|shot|wait  -A <Argumente>
# click: "x,y" relativ zum Bild (ed60_shot-Bild), key: SendKeys-Text (z. B. "{ENTER}", "{DOWN}", "q"), shot: Dateiname
param([string]$Cmd, [string]$A = "", [string]$Title = "")
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint c, uint t);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
 [DllImport("user32.dll")] public static extern void keybd_event(byte v, byte s, uint f, UIntPtr e);
 public delegate bool EP(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(EP p, IntPtr l);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, System.Text.StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 public static IntPtr Find(uint pid){ IntPtr f=IntPtr.Zero; EnumWindows((h,l)=>{ uint p; GetWindowThreadProcessId(h,out p); if(p==pid && IsWindowVisible(h)){ var sb=new System.Text.StringBuilder(64); GetClassName(h,sb,64); if(sb.ToString()=="UnrealWindow"){f=h;return false;} } return true;}, IntPtr.Zero); return f; }
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L,T,R,B; } }
"@
if ($Title) { $h = (Get-Process UnrealEditor | Where-Object { $_.MainWindowTitle -like "*$Title*" } | Select -First 1).MainWindowHandle }
else { $p = Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object { $_.CommandLine -like '*-game*' } | Select -First 1
if (-not $p) { "kein Standalone"; exit 1 }
$h = [W]::Find([uint32]$p.ProcessId) }
if (-not $h) { "kein Fenster"; exit 1 }
$r = New-Object W+RECT; [void][W]::GetWindowRect($h, [ref]$r)
switch ($Cmd) {
 "click" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300
   $xy = $A.Split(","); $x = $r.L + [int]$xy[0]; $y = $r.T + [int]$xy[1]
   [void][W]::SetCursorPos($x-3, $y); Start-Sleep -Milliseconds 100; [void][W]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 150
   [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 80; [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero); "klick $x,$y" }
 "hold" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 200; $p=$A.Split(","); $vk=[byte][char]$p[0].ToUpper(); $sc=[byte][W]::MapVirtualKey($vk,0); [W]::keybd_event($vk,$sc,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds ([int]$p[1]); [W]::keybd_event($vk,$sc,2,[UIntPtr]::Zero); "hold $A" }
 "turn" { $p=$A.Split(","); [W]::mouse_event(1,[BitConverter]::ToUInt32([BitConverter]::GetBytes([int]$p[0]),0),[BitConverter]::ToUInt32([BitConverter]::GetBytes([int]$p[1]),0),0,[UIntPtr]::Zero); "turn $A" }
 "rclick" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300; $xy = $A.Split(","); $x = $r.L + [int]$xy[0]; $y = $r.T + [int]$xy[1]; [void][W]::SetCursorPos($x-3, $y); Start-Sleep -Milliseconds 100; [void][W]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 150; [W]::mouse_event(8,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 80; [W]::mouse_event(16,0,0,0,[UIntPtr]::Zero); "rklick $x,$y" }
 "wheel" { [void][W]::SetForegroundWindow($h); $xy=$A.Split(","); [void][W]::SetCursorPos($r.L+[int]$xy[0], $r.T+[int]$xy[1]); Start-Sleep -Milliseconds 200; [W]::mouse_event(0x800,0,0,[BitConverter]::ToUInt32([BitConverter]::GetBytes([int]$xy[2]),0),[UIntPtr]::Zero); "wheel" }
 "move" { [void][W]::SetForegroundWindow($h); $xy = $A.Split(","); [void][W]::SetCursorPos($r.L+[int]$xy[0], $r.T+[int]$xy[1]); "move" }
 "key" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300; [System.Windows.Forms.SendKeys]::SendWait($A); "taste $A" }
 "burst" { $p=$A.Split(","); $name=$p[0]; $cnt=[int]$p[1]; $ms=[int]$p[2]; $w = $r.R-$r.L; $hh = $r.B-$r.T
   for($i=0;$i -lt $cnt;$i++){ $bmp = New-Object System.Drawing.Bitmap $w,$hh; $g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc(); [void][W]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc); $g.Dispose()
     $bmp.Save("H:/ASH/Saved/qa/ui74/$($name)_$i.png", [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose(); Start-Sleep -Milliseconds $ms }; "burst $name" }
 "vk" { [void][W]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300; $vk=[byte][int]$A; $sc=[byte][W]::MapVirtualKey($vk,0); [W]::keybd_event($vk,$sc,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 60; [W]::keybd_event($vk,$sc,2,[UIntPtr]::Zero); "vk $A" }
 "shot" { $w = $r.R-$r.L; $hh = $r.B-$r.T; $bmp = New-Object System.Drawing.Bitmap $w,$hh
   $g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc(); [void][W]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc); $g.Dispose()
   $bmp.Save("H:/ASH/Saved/qa/ui74/$A.png", [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose(); "bild $A" }
}
