#!/bin/bash
# ed57: Spielstände sichern / byte-gleich zurückgeben. Aufruf: ed57_saves.sh sichern | zurueck
S=/h/ASH/Saved; Q=$S/qa/ui57
if [ "$1" = sichern ]; then
  rm -rf $Q/_saves_vorher; cp -a $S/SaveGames $Q/_saves_vorher; (cd $S/SaveGames && md5sum * > $Q/saves_md5.txt); wc -l < $Q/saves_md5.txt
else
  rm -rf $S/SaveGames; cp -a $Q/_saves_vorher $S/SaveGames
  (cd $S/SaveGames && md5sum -c --quiet $Q/saves_md5.txt && echo "SAVES byte-gleich"; ls | wc -l)
fi
