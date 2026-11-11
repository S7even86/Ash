#!/bin/sh
# Zwei-Spieler-Beitritt als Regression: bricht ab, wenn die Sperre liegt (Setup meldet Fehler).
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
cd /g/Game
N0=$(wc -l < H:/ASH/Saved/Logs/Ash.log)
Tools/speicher_umbau/beitritt_setup.sh ${2:-verschieden} > /tmp/bs.txt 2>&1 || { cat /tmp/bs.txt | tail -3; echo ABBRUCH; exit 1; }
node Tools/speicher_umbau/mcp_call.mjs ConfigSettingsToolset.ConfigSettingsToolset SetSectionProperties "{\"containerName\":\"Editor\",\"categoryName\":\"LevelEditor\",\"sectionName\":\"PlayIn\",\"propertiesJson\":\"{\\\"PlayNumberOfClients\\\":${KLIENTEN:-2}}\"}" >/dev/null
timeout 60 "$PY" Tools/ue_remote.py G:/Game/Tools/speicher_umbau/${SKRIPT:-beitritt.py} --timeout 40 2>&1 | tail -1
for i in $(seq 1 50); do sleep 5; tail -n +$N0 H:/ASH/Saved/Logs/Ash.log | grep -q "PROBE done" && break; done
tail -n +$N0 H:/ASH/Saved/Logs/Ash.log | grep "PROBE\|SetTimer passed" | grep -v LogBlueprint | cut -c30-230 | tail -14
Tools/speicher_umbau/beitritt_ende.sh $1 2>&1 | tail -1
