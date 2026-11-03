#!/usr/bin/env bash
# Startet eine Play-Prüfung im laufenden Editor und wartet auf ihr Urteil im Log.
# Aufruf (Git Bash, im Repo-Wurzelordner):  Tools/run_check.sh Tools/check_weather.py ASH-WEATHERCHECK [Filter]
#   Filter (optional, regulärer Ausdruck): nur diese Zeilen der Prüfung zeigen; das Urteil kommt immer.
# Holt den Editor vorher in den Vordergrund (im Hintergrund drosselt er auf wenige Bilder je Sekunde).
# Ende: Urteil gefunden (Exit 0 bei PASSED, 1 bei FAILED), Absturz des Editors (2), 5 Minuten ohne Urteil (3) oder Karte danach anders als ungespeichert markiert als davor (4).
script="$1"; tag="$2"; filter="${3:-.}"
# aktives Log: Ash.log, oder Ash_2.log, wenn Ash.log beim Editor-Start noch von einem anderen Programm gehalten wurde (07.10.)
log=$(ls -t G:/Game/Ash/Saved/Logs/Ash.log G:/Game/Ash/Saved/Logs/Ash_2.log 2>/dev/null | head -1)
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
lock=G:/Game/Ash/Saved/ash_pie.lock   # Play-Schloss: nur eine Play-Sitzung zugleich (mehrere Chats/Agenten am selben Editor, 08.10.); älter als 15 min = verwaist
for _ in $(seq 1 180); do
  if [ -f "$lock" ] && [ $(( $(date +%s) - $(stat -c %Y "$lock") )) -lt 900 ]; then sleep 5; else break; fi
done
echo "$tag $$ $(date '+%H:%M:%S')" > "$lock"; trap 'rm -f "$lock"' EXIT
powershell -NoProfile -File G:/Game/Tools/editor_foreground.ps1 >/dev/null
karte() { "$py" G:/Game/Tools/ue_remote.py "import unreal; print('ASH-KARTE', sorted(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))" 2>/dev/null | grep -a ASH-KARTE | tr -d '\r'; }
vorher=$(karte)
before=$(grep -a -c "$tag" "$log")
"$py" G:/Game/Tools/ue_remote.py "G:/Game/$script" 2>&1 | grep -a -v "^$" | grep -a "rror\|Traceback" | head -5
for _ in $(seq 1 150); do
  new=$(grep -a "$tag" "$log" | tail -n +$((before + 1)))
  if echo "$new" | grep -q "$tag \(PASSED\|FAILED\)"; then break; fi
  if ! tasklist 2>/dev/null | grep -qi "UnrealEditor.exe"; then echo "EDITOR ABGESTÜRZT"; exit 2; fi
  sleep 2
done
new=$(grep -a "$tag" "$log" | tail -n +$((before + 1)) | sed 's/^\[[^]]*\]\[[^]]*\]LogPython: //')
echo "$new" | grep -a -v "$tag \(PASSED\|FAILED\|gestartet\)" | grep -a -E "$filter" | cut -c1-420
verdict=$(echo "$new" | grep -a "$tag \(PASSED\|FAILED\)" | tail -1)
[ -z "$verdict" ] && { echo "KEIN URTEIL nach 5 Minuten"; exit 3; }
echo "$verdict" | cut -c1-1500
nachher=$(karte)
[ "$vorher" = "$nachher" ] || { echo "KARTE VERÄNDERT: $vorher -> $nachher"; exit 4; }
echo "$verdict" | grep -q PASSED
