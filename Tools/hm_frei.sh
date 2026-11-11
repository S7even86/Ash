#!/bin/bash
# Gibt 0 zurück, wenn im Editor kein Play läuft (letzter PIE-Start im Log ist beendet). Aufruf vor jedem Skript.
L=/h/ASH/Saved/Logs/Ash.log
a=$(grep -n "PIE: Play in editor total start time" $L | tail -1 | cut -d: -f1); b=$(grep -n "Shutting down PIE online subsystems" $L | tail -1 | cut -d: -f1)
[ "${a:-0}" -le "${b:-0}" ] && exit 0
echo "Play läuft (Start Zeile $a, Ende $b)"; exit 1
