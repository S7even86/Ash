#!/bin/bash
S=/h/ASH/Saved
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='UnrealEditor.exe'\" | Where-Object { \$_.CommandLine -like '*-game*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"
sleep 3
rm -rf $S/SaveGames; mv $S/SaveGames_ed60_orig $S/SaveGames
(cd $S/SaveGames && md5sum -c --quiet /tmp/ed60_sa_vorher.md5 2>&1 | head -3; echo "Pruefsummen Rueckgabe: ${PIPESTATUS[0]}")
rm -f $S/ash_pie.lock
