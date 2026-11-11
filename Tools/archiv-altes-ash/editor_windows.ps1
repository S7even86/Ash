# Listet die sichtbaren Fenster des Unreal Editors (Handle|Titel|Größe); mit -Capture <Handle> wird ein Fenster als PNG
# nach Ash/Saved/Screenshots/editor_window.png fotografiert (z. B. um einen blockierenden Dialog zu lesen).
param([string]$Capture = "")
Add-Type @'
using System; using System.Runtime.InteropServices; using System.Text; using System.Collections.Generic;
public class W {
  public delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(P p, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static List<string> List(uint pid) {
    var res = new List<string>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p);
      if (p == pid && IsWindowVisible(h)) { var s = new StringBuilder(256); GetWindowText(h, s, 256); RECT r; GetWindowRect(h, out r);
        res.Add(h.ToInt64() + "|" + s + "|" + (r.R - r.L) + "x" + (r.B - r.T)); }
      return true; }, IntPtr.Zero);
    return res;
  }
}
'@
$proc = Get-Process UnrealEditor | Sort-Object WorkingSet64 -Descending | Select-Object -First 1
$list = [W]::List([uint32]$proc.Id)
$list | ForEach-Object { $_ }
if ($Capture) {
  Add-Type -AssemblyName System.Drawing
  $h = [IntPtr][int64]$Capture
  $r = New-Object W+RECT; [void][W]::GetWindowRect($h, [ref]$r)
  $bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
  $g = [System.Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc(); [void][W]::PrintWindow($h, $hdc, 2); $g.ReleaseHdc($hdc)
  $bmp.Save("G:\Game\Ash\Saved\Screenshots\editor_window.png")
  "gespeichert"
}
