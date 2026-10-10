# Hält Bildschirm und PC wach, solange dieses Skript läuft (wie ein Videoplayer: SetThreadExecutionState, keine Einstellung wird
# geändert; endet das Skript, gilt wieder alles wie vorher). Für lange Prüfrunden nachts: bei ausgeschaltetem Bildschirm konnte der
# Editor keine Grafik-Ressourcen anlegen („Out of video memory“). Aufruf: powershell -NoProfile -File G:/Game/Tools/anzeige_wach.ps1 [Stunden]
param([double]$Stunden = 6)
Add-Type -Namespace Ash -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$ES_CONTINUOUS = [uint32]"0x80000000"; $ES_SYSTEM = [uint32]1; $ES_DISPLAY = [uint32]2
$ende = (Get-Date).AddHours($Stunden)
while ((Get-Date) -lt $ende) {
  [Ash.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM -bor $ES_DISPLAY) | Out-Null
  Start-Sleep -Seconds 50
}
[Ash.Power]::SetThreadExecutionState($ES_CONTINUOUS) | Out-Null
