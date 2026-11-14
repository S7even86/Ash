#!/bin/bash
# Standalone-Start mit Kopie der Spielstaende: ed60_standalone.sh <sekunden> [Zusatzargumente]; Bilder per ed60_shot.ps1 in ui60/sa_N.png. Spielstaende danach byte-gleich zurueck.
S=/h/ASH/Saved; T=${1:-60}; shift
[ -e $S/ash_pie.lock ] && { echo "ash_pie.lock"; exit 3; }
touch $S/ash_pie.lock
(cd $S/SaveGames && md5sum * > /tmp/ed60_sa_vorher.md5)
cp -a $S/SaveGames $S/SaveGames_ed60_orig
EXE="/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"
rm -f $S/qa/ui60/sa_*.png
"$EXE" "H:/ASH/Ash.uproject" -game -windowed -ResX=1280 -ResY=720 -log -nosplash -ForceLogFlush "$@" > /dev/null 2>&1 &
sleep 8
PID=$(powershell -NoProfile -Command "(Get-Process UnrealEditor | Where-Object {\$_.MainWindowTitle -like '*Ash*' -and \$_.CommandLine -ne \$null} | Select -First 1).Id" 2>/dev/null)
N=0
while [ $N -lt $((T/5)) ]; do
  powershell -NoProfile -ExecutionPolicy Bypass -File G:/Game/Tools/ed60_shot.ps1 -Out "H:/ASH/Saved/qa/ui60/sa_$(printf %02d $N).png" 2>&1 | head -2
  sleep 4; N=$((N+1))
done
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='UnrealEditor.exe'\" | Where-Object { \$_.CommandLine -like '*-game*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"
sleep 3
rm -rf $S/SaveGames; mv $S/SaveGames_ed60_orig $S/SaveGames
(cd $S/SaveGames && md5sum -c --quiet /tmp/ed60_sa_vorher.md5 2>&1 | head -3; echo "Pruefsummen Rueckgabe: ${PIPESTATUS[0]}")
rm -f $S/ash_pie.lock
