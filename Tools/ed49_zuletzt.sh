#!/bin/bash
# ED49: AshZuletzt-Test im Play mit Kopien der Spielstaende (S7evens Dateien beiseite, danach zurueck). Aufruf: Tools/ed49_zuletzt.sh
S=/h/ASH/Saved; LOG=$S/Logs/Ash.log
[ -e $S/ash_pie.lock ] && { echo "ash_pie.lock liegt"; exit 3; }
STAMP=$(date +%H%M%S); (cd $S/SaveGames && md5sum * > /tmp/ed49_sav_vorher.md5)
touch $S/ash_pie.lock; mv $S/SaveGames $S/SaveGames_hm_beiseite_$STAMP && mkdir $S/SaveGames
cp $S/qa/hm/ed49_daten/*.sav $S/SaveGames/
N0=$(wc -l < $LOG)
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/ed49_zuletzt.py" 120 3 > /tmp/ed49_z.log 2>&1
for i in $(seq 1 40); do tail -n +$((N0+1)) $LOG | grep -q "ED49-ZULETZT \(PASSED\|FAILED\)" && break; sleep 3; done
tail -n +$((N0+1)) $LOG | grep "ED49-ZULETZT" | cut -c1-260
python -c "
import re,os,time
f='H:/ASH/Saved/SaveGames/SAVE_BED8FF2340B8DEB78449C1B7F8D210A2.sav'
b=open(f,'rb').read(); i=b.find(b'AshZuletzt'); print('DATEI BED8 AshZuletzt', re.search(rb'\x0b\x00\x00\x00(1[0-9]{9})\x00',b[i:i+200]).group(1), 'mtime', int(os.path.getmtime(f)), 'jetzt', int(time.time()))"
mv $S/SaveGames $S/SaveGames_hm_lauf_$STAMP; mv $S/SaveGames_hm_beiseite_$STAMP $S/SaveGames
(cd $S/SaveGames && md5sum -c --quiet /tmp/ed49_sav_vorher.md5 2>&1 | head -3; echo "Pruefsummen Rueckgabe: ${PIPESTATUS[0]}"); rm -f $S/ash_pie.lock
