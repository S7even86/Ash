#!/bin/bash
# Zwei-Spieler-Prüfung Lager-Aussehen (ed28_speichern.py). Sichert S7evens Spielstände beiseite, legt sie danach zurück (Prüfsummen-Vergleich).
# Legt ash_pie.lock an, stellt S7evens Spielstände beiseite und danach wieder her (Prüfsummen-Vergleich), gibt die ED28-SPEICHERN-Zeilen aus.
# Aufruf: Tools/hm_play.sh [timeout_s]
S=/h/ASH/Saved
LOG=$(ls -t $S/Logs/Ash*.log | head -1)   # neuestes Log (zweiter Editor schreibt Ash_2.log)
# Play-Schloss eines anderen Chats: warten, bis es weg oder älter als 15 Minuten ist (wie ash_fenster_pruefung.py)
W=0
while [ -e $S/ash_pie.lock ] && [ $(( $(date +%s) - $(stat -c %Y $S/ash_pie.lock) )) -lt 900 ] && [ $W -lt "${3:-0}" ]; do sleep 5; W=$((W+5)); done
if [ -e $S/ash_pie.lock ] && [ $(( $(date +%s) - $(stat -c %Y $S/ash_pie.lock) )) -lt 900 ]; then echo "ash_pie.lock liegt (anderer Chat spielt). Abbruch."; exit 3; fi
STAMP=$(date +%H%M%S)
BASE=/tmp/ed28_sg2_vorher.md5
(cd $S/SaveGames && md5sum * > $BASE 2>/dev/null)
touch $S/ash_pie.lock
mv $S/SaveGames $S/SaveGames_hm_beiseite_$STAMP && mkdir $S/SaveGames
N0=$(wc -l < $LOG)
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/ed28_speichern.py" 300 6 > /tmp/ed28_speichern_start.log 2>&1
T=0
while [ $T -lt "${1:-240}" ]; do
  if tail -n +$((N0+1)) $LOG | grep -q "ED28-SPEICHERN \(PASSED|FAILED\|FAILED\)"; then
    sleep 6; break
  fi
  if grep -q "PASSED|FAILED\|Skript fehlgeschlagen\|Traceback" /tmp/ed28_speichern_start.log && ! tail -n +$((N0+1)) $LOG | grep -q "ED28-SPEICHERN gestartet"; then break; fi
  sleep 3; T=$((T+3))
done
tail -n +$((N0+1)) $LOG | grep "ED28-SPEICHERN\|Blueprint Runtime Error\|Accessed None" | cut -c1-260 | head -${2:-80}
cat /tmp/ed28_speichern_start.log | grep -v "^ED28-SPEICHERN gestartet" | head -8
# Aufräumen: Spielstände zurück
if [ -n "$(ls -A $S/SaveGames 2>/dev/null)" ]; then mv $S/SaveGames $S/SaveGames_hm_lauf_$STAMP; else rmdir $S/SaveGames; fi
mv $S/SaveGames_hm_beiseite_$STAMP $S/SaveGames
(cd $S/SaveGames && md5sum -c --quiet $BASE 2>&1 | head -3; echo "Prüfsummen-Vergleich Rückgabe: ${PIPESTATUS[0]}")
rm -f $S/ash_pie.lock
