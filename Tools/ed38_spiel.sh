#!/bin/bash
# Play-Prüfung der Spielfigur in Bewegung (Plan-Datei H:/ASH/Saved/qa/hm/ed38_plan.json, siehe ed38_spiel.py).
# Legt ash_pie.lock an, stellt S7evens Spielstände beiseite und danach wieder her (Prüfsummen-Vergleich), gibt die ED38-SPIEL-Zeilen aus.
# Aufruf: Tools/hm_play.sh [timeout_s]
S=/h/ASH/Saved
LOG=$(ls -t $S/Logs/Ash*.log | head -1)   # neuestes Log (zweiter Editor schreibt Ash_2.log)
# Play-Schloss eines anderen Chats: warten, bis es weg oder älter als 15 Minuten ist (wie ash_fenster_pruefung.py)
W=0
while [ -e $S/ash_pie.lock ] && [ $(( $(date +%s) - $(stat -c %Y $S/ash_pie.lock) )) -lt 900 ] && [ $W -lt "${3:-0}" ]; do sleep 5; W=$((W+5)); done
if [ -e $S/ash_pie.lock ] && [ $(( $(date +%s) - $(stat -c %Y $S/ash_pie.lock) )) -lt 900 ]; then echo "ash_pie.lock liegt (anderer Chat spielt). Abbruch."; exit 3; fi
STAMP=$(date +%H%M%S)
(cd $S/SaveGames && md5sum * > /tmp/ed38_sav.md5 2>/dev/null)
touch $S/ash_pie.lock
mv $S/SaveGames $S/SaveGames_hm_beiseite_$STAMP && mkdir $S/SaveGames
N0=$(wc -l < $LOG)
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/ed38_spiel.py" 300 6 > /tmp/ed38_spiel_start.log 2>&1
T=0
while [ $T -lt "${1:-240}" ]; do
  if tail -n +$((N0+1)) $LOG | grep -q "ED38-SPIEL \(PASSED\|FAILED\)"; then
    sleep 6; break
  fi
  if grep -q "FAILED\|Skript fehlgeschlagen\|Traceback" /tmp/ed38_spiel_start.log && ! tail -n +$((N0+1)) $LOG | grep -q "ED38-SPIEL gestartet"; then break; fi
  sleep 3; T=$((T+3))
done
tail -n +$((N0+1)) $LOG | grep "ED38-SPIEL\|Blueprint Runtime Error\|Accessed None" | cut -c1-260 | head -${2:-80}
cat /tmp/ed38_spiel_start.log | grep -v "^ED38-SPIEL gestartet" | head -8
# Aufräumen: Spielstände zurück
if [ -n "$(ls -A $S/SaveGames 2>/dev/null)" ]; then mv $S/SaveGames $S/SaveGames_hm_lauf_$STAMP; else rmdir $S/SaveGames; fi
mv $S/SaveGames_hm_beiseite_$STAMP $S/SaveGames
(cd $S/SaveGames && md5sum -c --quiet /tmp/ed38_sav.md5 2>&1 | head -3; echo "Prüfsummen-Vergleich Rückgabe: ${PIPESTATUS[0]}")
rm -f $S/ash_pie.lock
