# Listet alle sichtbaren Fenstertitel (EnumWindows) mit Größe, für die Suche nach dem Play-Fenster.
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text; using System.Collections.Generic;
public class HmW {
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr l);
  public delegate bool EnumWindowsProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static List<string> Alle() { var l = new List<string>();
    EnumWindows((h, p) => { var sb = new StringBuilder(256); GetWindowText(h, sb, 256); RECT r; GetWindowRect(h, out r);
      if (IsWindowVisible(h) && sb.Length > 0) l.Add(sb.ToString() + " | " + (r.R - r.L) + "x" + (r.B - r.T) + " @" + r.L + "," + r.T); return true; }, IntPtr.Zero);
    return l; }
}
"@
[HmW]::Alle() | ForEach-Object { Write-Output $_ }
