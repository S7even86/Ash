#!/bin/bash
# Führt ein Editor-Skript aus und wiederholt, solange der Editor beschäftigt ist (anderer Chat im Play: "Play läuft", "Remote party failed").
# Aufruf: Tools/hm_ue.sh "<skript.py> <args>" [timeout] [versuche]     (bei vielen Versuchen im Hintergrund starten)
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
for i in $(seq 1 "${3:-6}"); do
  out=$("$PY" -I /g/Game/Tools/ue_remote.py "$1" --project Ash --timeout "${2:-300}" 2>&1)
  if echo "$out" | grep -q "Remote party failed\|kein laufender Editor\|RuntimeError: Play l"; then [ "${3:-6}" -gt 6 ] && sleep 4; continue; fi
  echo "$out"; exit 0
done
echo "$out" | tail -3; exit 1
