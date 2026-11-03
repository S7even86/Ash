# Editor frisch starten (10.10.2026, Prüfrunde nachts): nach „Out of video memory“ bzw. vorbeugend, wenn der Grafikspeicher voll läuft.
# Sichert eine vorhandene Wiederherstellungsdatei (PackageRestoreData.json) mit Zeitstempel, beendet den Editor, schaltet die
# Wiederherstellungs-Abfrage für diesen einen Start ab (Zwischenstände bleiben im Ordner Autosaves liegen) und startet mit L_AshTests_V2.
# Nur benutzen, wenn S7even nicht am Editor arbeitet (sonst gingen seine ungespeicherten Änderungen verloren).
# Aufruf: powershell -NoProfile -File G:/Game/Tools/editor_neustart.ps1
$d = "G:\Game\Ash\Saved\Autosaves"
$j = "$d\PackageRestoreData.json"
if (Test-Path $j) { Copy-Item $j ("$d\PackageRestoreData_neustart_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".json") }
Get-Process UnrealEditor -ErrorAction SilentlyContinue | Stop-Process -Force -Confirm:$false
Start-Sleep -Seconds 5
if (Test-Path $j) {
  $t = Get-Content $j -Raw -Encoding Unicode
  Set-Content $j ($t -replace '"RestoreEnabled"\s*:\s*true', '"RestoreEnabled": false') -Encoding Unicode
}
Start-Process -FilePath "G:\Unreal Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList '"G:\Game\Ash\Ash.uproject"', '/Game/Ash/Dev/Maps/L_AshTests_V2'
"ASH-NEUSTART gestartet"
