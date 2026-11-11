# Nachtwache für den Editor (09.11.2026): wird von der geplanten Aufgabe „Nachtwache“ alle 20 Minuten aufgerufen.
# Editor fehlt -> starten. Editor antwortet zweimal hintereinander nicht (>= 20 min) -> hart beenden und starten.
# Vor dem Start: Wiederherstellungsdatei kopieren (nicht wegschieben) und die Abfrage für diesen Start abschalten,
# sonst bleibt der Start nachts am Dialog hängen. Zwischenstände bleiben in Saved/Autosaves.
# Liegengebliebene Absturzfenster (CrashReportClientEditor) werden geschlossen.
# Aufruf: powershell -NoProfile -File G:/Game/Tools/nachtwache_editor.ps1   (Ausgabe: eine Zeile WACHE …)
$exe  = "G:\Unreal Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$proj = "H:\ASH\Ash.uproject"
$d    = "H:\ASH\Saved\Autosaves"
$j    = "$d\PackageRestoreData.json"
$merk = "$env:TEMP\ash_nachtwache_haengt.txt"

function Starte {
  if (Test-Path $j) {
    Copy-Item $j ("$d\PackageRestoreData_nachtwache_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".json")
    $t = Get-Content $j -Raw -Encoding Unicode
    Set-Content $j ($t -replace '"RestoreEnabled"\s*:\s*true', '"RestoreEnabled": false') -Encoding Unicode
  }
  Start-Process -FilePath $exe -ArgumentList ('"' + $proj + '"')
}

Get-Process CrashReportClientEditor -ErrorAction SilentlyContinue | Stop-Process -Force -Confirm:$false
$p = Get-Process UnrealEditor -ErrorAction SilentlyContinue | Select-Object -First 1

if (-not $p) {
  Remove-Item $merk -ErrorAction SilentlyContinue
  Starte; "WACHE NEUSTART (Editor fehlte)"; exit
}
if ($p.Responding) {
  Remove-Item $merk -ErrorAction SilentlyContinue
  "WACHE OK (laeuft seit " + $p.StartTime.ToString("HH:mm") + ")"; exit
}
# Fenster antwortet nicht, aber Ash.log schreibt noch: ein Skript läuft (Bauer im Editor), kein Hänger (12.11.)
# Lebenszeichen auch aus Skript-Ausgaben in Saved/qa (Scans schreiben dorthin, nicht ins Log)
$log = @(Get-Item "H:\ASH\Saved\Logs\Ash.log" -ErrorAction SilentlyContinue) + @(Get-ChildItem "H:\ASH\Saved\qa" -Recurse -File -ErrorAction SilentlyContinue) | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($log -and ((Get-Date) - $log.LastWriteTime).TotalMinutes -lt 20) {
  Remove-Item $merk -ErrorAction SilentlyContinue
  "WACHE BESCHAEFTIGT (Fenster antwortet nicht, Ash.log schreibt noch)"; exit
}
if (-not (Test-Path $merk)) {
  Set-Content $merk (Get-Date -Format o)
  "WACHE HAENGT (erstes Mal, naechste Runde Neustart)"; exit
}
# ponytail: „antwortet nicht“ = Windows-Fensterzustand; ein Hänger ohne Fenster (Bild steht, Fenster antwortet) fällt durch, dann prüft der Wach-Chat Ash.log.
Remove-Item $merk -ErrorAction SilentlyContinue
$p | Stop-Process -Force -Confirm:$false
Start-Sleep -Seconds 10
Starte; "WACHE NEUSTART (Editor hing)"
