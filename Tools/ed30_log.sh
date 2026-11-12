#!/bin/bash
# ed30: Zeilen des letzten Play-Laufs (HM-BEW py/PASSED) aus dem Editor-Log; Aufruf: Tools/ed30_log.sh [Muster]
LOG=$(ls -t /h/ASH/Saved/Logs/Ash*.log | head -1)
N=$(grep -n "HM-BEW gestartet" "$LOG" | tail -1 | cut -d: -f1)
tail -n +$N "$LOG" | grep -E "HM-BEW (py|geben|.*PASSED|.*FAILED)|${1:-ZZZZ}" | grep -v "TRASH_BPC" | cut -c28-700
