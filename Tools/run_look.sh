#!/usr/bin/env bash
# Startet den Bilder-Spike Tools/spike_weather_look.py und wartet auf "ASH-LOOK fertig" (oder Fehler/Absturz).
log="G:/Game/Ash/Saved/Logs/Ash.log"
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
powershell -NoProfile -File G:/Game/Tools/editor_foreground.ps1 >/dev/null
before=$(grep -a -c "ASH-LOOK" "$log")
"$py" G:/Game/Tools/ue_remote.py G:/Game/Tools/spike_weather_look.py --timeout 30 | grep -a -i "error\|fehl"
for _ in $(seq 1 200); do
  grep -a "ASH-LOOK" "$log" | tail -n +$((before + 1)) | grep -q "fertig\|Fehler" && break
  tasklist | grep -qi UnrealEditor || { echo "EDITOR ABGESTÜRZT"; exit 2; }
  sleep 2
done
grep -a "ASH-LOOK" "$log" | tail -n +$((before + 1)) | sed 's/.*LogPython: //' | grep -v gestartet
