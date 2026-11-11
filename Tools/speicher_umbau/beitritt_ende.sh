#!/bin/sh
# Raeumt nach dem Test auf: Schalter aus, Clients 1, Ordner zurueck, Pruefsumme. Argument: Name fuer Testordner (z. B. lauf14)
export MSYS_NO_PATHCONV=1
S=/h/ASH/Saved
cd /g/Game
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
timeout 60 "$PY" Tools/ue_remote.py "G:/Game/Tools/speicher_umbau/aufraeumen.py"
node Tools/speicher_umbau/mcp_call.mjs ConfigSettingsToolset.ConfigSettingsToolset SetSectionProperties '{"containerName":"Editor","categoryName":"LevelEditor","sectionName":"PlayIn","propertiesJson":"{\"PlayNumberOfClients\":1}"}'
sleep 6
rm -f $S/ash_pie.lock
mv $S/SaveGames $S/SaveGames_probe_$1 && mv $S/SaveGames_speicher_beiseite14 $S/SaveGames
cd $S/SaveGames && md5sum -c /g/Game/Tools/speicher_umbau/SaveGames_vorher.md5 2>&1 | grep -c ": OK"
