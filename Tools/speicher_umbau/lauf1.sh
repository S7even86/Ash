#!/bin/sh
# Aufruf: lauf1.sh <skript.py> <Testordner-Name>  -- ein Spieler im Editor-Play, Spielstaende beiseite, danach zurueck + md5.
export MSYS_NO_PATHCONV=1
S=/h/ASH/Saved
[ -e $S/ash_pie.lock ] && { echo "Lock vorhanden"; exit 1; }
B=$S/SaveGames_speicher_beiseite_$2
mv $S/SaveGames $B && mkdir $S/SaveGames
cp $B/DefaultServerSave.sav $B/SAVE_C59170234291977E014B118C63B275EB.sav $B/SAVE_LocalData.sav $B/SAVE_Customization.sav $S/SaveGames/
[ -n "$FULL" ] && cp $B/*.sav $S/SaveGames/
[ -n "$EXTRA" ] && cp $EXTRA $S/SaveGames/
touch $S/ash_pie.lock
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
cd /g/Game
LOG=$S/Logs/Ash.log
N0=$(wc -l < $LOG)
timeout 60 "$PY" Tools/ue_remote.py "G:/Game/Tools/speicher_umbau/$1" --timeout 40
for i in $(seq 1 60); do sleep 5; tail -n +$N0 $LOG | grep -q "PROBE done" && break; done
tail -n +$N0 $LOG | grep "PROBE" | cut -c1-260
timeout 60 "$PY" Tools/ue_remote.py "G:/Game/Tools/speicher_umbau/aufraeumen.py" --timeout 40
rm -f $S/ash_pie.lock
mv $S/SaveGames $S/SaveGames_probe_$2 && mv $B $S/SaveGames
cd $S/SaveGames && md5sum -c /g/Game/Tools/speicher_umbau/SaveGames_vorher.md5 2>&1 | grep -c ": OK"
