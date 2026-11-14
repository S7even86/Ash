# ed65: Editor (nicht das Standalone-Fenster) hart beenden und starten wie Tools/nachtwache_editor.ps1 (Wiederherstellungsdatei kopieren, Abfrage aus).
$exe = "G:\Unreal Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"; $proj = "H:\ASH\Ash.uproject"
$d = "H:\ASH\Saved\Autosaves"; $j = "$d\PackageRestoreData.json"
$ed = Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object { $_.CommandLine -notlike '*-game*' }
foreach ($p in $ed) { Stop-Process -Id $p.ProcessId -Force -Confirm:$false }
Start-Sleep -Seconds 10
Get-Process CrashReportClientEditor -ErrorAction SilentlyContinue | Stop-Process -Force -Confirm:$false
if (Test-Path $j) {
  Copy-Item $j ("$d\PackageRestoreData_ed65_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".json")
  $t = Get-Content $j -Raw -Encoding Unicode
  Set-Content $j ($t -replace '"RestoreEnabled"\s*:\s*true', '"RestoreEnabled": false') -Encoding Unicode
}
Start-Process -FilePath $exe -ArgumentList ('"' + $proj + '"')
"neu gestartet"
