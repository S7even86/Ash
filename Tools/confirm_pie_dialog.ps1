# Bestätigt den Dialog "Blueprint Asset Compilation Error" (Play trotz Fehler starten): Umschalt+Tab auf
# "Play in Editor", dann Enter. Tritt auf, solange ein fehlerhaftes Hersteller-Blueprint geladen ist (DVS-Movie-Render-Actor).
param([string]$Keys = "+{TAB}{ENTER}")
$l = & "G:\Game\Tools\editor_windows.ps1" | Where-Object { $_ -like "*Blueprint Asset Compilation Error*" }
if (-not $l) { "kein Dialog"; exit }
$h = [int64]($l -split "\|")[0]
Add-Type '[DllImport("user32.dll")] public static extern bool SetForegroundWindow(System.IntPtr h);' -Name F -Namespace N
[void][N.F]::SetForegroundWindow([IntPtr]$h); Start-Sleep -Milliseconds 300
(New-Object -ComObject WScript.Shell).SendKeys($Keys)
"gesendet $Keys"
