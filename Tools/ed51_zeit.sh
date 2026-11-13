#!/bin/bash
# ED51: Spielzeit-Zaehler im Play (Kopien der Spielstaende, danach zurueck). Aufruf: Tools/ed51_zeit.sh
S=/h/ASH/Saved; LOG=$(ls -t $S/Logs/Ash*.log | head -1)
[ -e $S/ash_pie.lock ] && { echo "ash_pie.lock liegt"; exit 3; }
STAMP=$(date +%H%M%S); (cd $S/SaveGames && md5sum * > /tmp/ed51_sav_vorher.md5)
touch $S/ash_pie.lock; mv $S/SaveGames $S/SaveGames_hm_beiseite_$STAMP && mkdir $S/SaveGames
cp $S/qa/hm/ed49_daten/*.sav $S/SaveGames/
N0=$(wc -l < $LOG)
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/ed51_zeit.py" 120 3 > /tmp/ed51_z.log 2>&1
for i in $(seq 1 60); do tail -n +$((N0+1)) $LOG | grep -q "ED51-ZEIT \(PASSED\|FAILED\)" && break; sleep 3; done
tail -n +$((N0+1)) $LOG | grep "ED51-ZEIT" | cut -c1-260
sleep 4
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/ed51_lies.py" 60 3 | grep ED51
mv $S/SaveGames $S/SaveGames_hm_lauf_$STAMP; mv $S/SaveGames_hm_beiseite_$STAMP $S/SaveGames
(cd $S/SaveGames && md5sum -c --quiet /tmp/ed51_sav_vorher.md5 2>&1 | head -3; echo "Pruefsummen Rueckgabe: ${PIPESTATUS[0]}"); rm -f $S/ash_pie.lock
