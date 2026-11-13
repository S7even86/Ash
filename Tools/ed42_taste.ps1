# ed42: echter Tastendruck (kurz, 100 ms) ins Play-Fenster; Aufruf per Popen. Vk 86 = V.
param([int]$Vk = 86, [string]$Suchwort = "NetMode")
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text;
public class K32 {
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr l);
  public delegate bool EnumWindowsProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte sc, uint f, UIntPtr e);
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
}
"@
$t = [IntPtr]::Zero
$cb = [K32+EnumWindowsProc]{ param($h, $l)
  if (-not [K32]::IsWindowVisible($h)) { return $true }
  $sb = New-Object System.Text.StringBuilder 512; [void][K32]::GetWindowText($h, $sb, 512)
  if ($sb.ToString() -like "*$Suchwort*") { $script:t = $h; return $false }
  return $true }
[void][K32]::EnumWindows($cb, [IntPtr]::Zero)
if ($t -eq [IntPtr]::Zero) { Write-Output "KEIN-FENSTER"; exit 2 }
[void][K32]::SetForegroundWindow($t); Start-Sleep -Milliseconds 300
$p = New-Object K32+POINT; $p.X = $X; $p.Y = $Y; [void][K32]::ClientToScreen($t, [ref]$p)
[void][K32]::SetForegroundWindow($t); Start-Sleep -Milliseconds 400
[K32]::keybd_event([byte]$Vk, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 100; [K32]::keybd_event([byte]$Vk, 0, 2, [UIntPtr]::Zero)
Write-Output "TASTE $Vk"
