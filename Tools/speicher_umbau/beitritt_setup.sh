#!/bin/sh
# Aufruf: beitritt_setup.sh verschieden|gleich  -- legt Test-SaveGames an (Originale nach SaveGames_speicher_beiseite14), Lock setzen.
# Rueckgabe danach: beitritt_ende.sh
set -e
export MSYS_NO_PATHCONV=1
S=/h/ASH/Saved
[ -e $S/ash_pie.lock ] && { echo "Lock vorhanden"; exit 1; }
B=$S/SaveGames_speicher_beiseite14
mv $S/SaveGames $B && mkdir $S/SaveGames
cp $B/DefaultServerSave.sav $B/SAVE_C59170234291977E014B118C63B275EB.sav $B/SAVE_LocalData.sav $S/SaveGames/
touch $S/ash_pie.lock
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
cd /g/Game
timeout 60 "$PY" Tools/ue_remote.py "G:/Game/Tools/speicher_umbau/mk_chars.py"
if [ "$1" = gleich ]; then cp $S/SaveGames/CHAR_TESTH_Host.sav $S/SaveGames/CHAR_TESTH_Gast.sav; fi
cp $B/SAVE_1EA42970488AFDFCDAC740B0728D5CC4.sav $S/SaveGames/DefaultServerSave.sav
cp $B/SAVE_1EA42970488AFDFCDAC740B0728D5CC4.sav $S/SaveGames/SAVE_8B0AFC7047F3908033AD7DBB326874BB.sav
rm $S/SaveGames/SAVE_C59170234291977E014B118C63B275EB.sav
ls $S/SaveGames
node Tools/speicher_umbau/mcp_call.mjs ConfigSettingsToolset.ConfigSettingsToolset SetSectionProperties '{"containerName":"Editor","categoryName":"LevelEditor","sectionName":"PlayIn","propertiesJson":"{\"PlayNumberOfClients\":2}"}'
