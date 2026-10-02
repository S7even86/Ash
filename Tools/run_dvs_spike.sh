#!/usr/bin/env bash
# Startet Tools/spike_dvs_night.py (Szenen: Tools/spike_dvs_scenes.json), bestätigt den Play-Dialog, baut den Bogen.
# Aufruf (Git Bash, Repo-Wurzel): Tools/run_dvs_spike.sh <ausgabe.jpg>
out="$1"; log=G:/Game/Ash/Saved/Logs/Ash.log; shots=G:/Game/Ash/Saved/Screenshots/WindowsEditor
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
nb=$(ls $shots | grep -c Highres); before=$(grep -a -c ASH-DVSNIGHT $log)
powershell -NoProfile -File G:/Game/Tools/editor_foreground.ps1 >/dev/null
"$py" G:/Game/Tools/ue_remote.py G:/Game/Tools/spike_dvs_night.py --timeout 90 | grep -a "rror"
for _ in $(seq 1 200); do
  grep -a ASH-DVSNIGHT $log | tail -n +$((before+1)) | grep -q "fertig\|Fehler" && break
  tasklist | grep -qi UnrealEditor || { echo "EDITOR ABGESTÜRZT"; exit 2; }
  powershell -NoProfile -File G:/Game/Tools/confirm_pie_dialog.ps1 | grep -v "kein Dialog"
  sleep 3
done
grep -a ASH-DVSNIGHT $log | tail -n +$((before+1)) | sed 's/.*LogPython: //' | grep -v gestartet
mapfile -t names < <(grep -a "ASH-DVSNIGHT shot" $log | tail -n +1 | tail -$(( $(ls $shots | grep -c Highres) - nb )) | sed -E 's/.*shot ([0-9]+) (.*)/\1 \2/')
mapfile -t files < <(ls $shots | grep Highres | sort | tail -n +$((nb+1)))
D=G:/Game/Ash/Saved/Screenshots/Ash_Vergleich/_dvs; mkdir -p $D; args=()
for i in "${!files[@]}"; do cp "$shots/${files[$i]}" "$D/${names[$i]}.png"; args+=("$D/${names[$i]}.png"); done
powershell -NoProfile -File G:/Game/Tools/sheet.ps1 -Out "$out" -Cols 4 -Width 470 "${args[@]}"
