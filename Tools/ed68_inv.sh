#!/bin/bash
# Standalone starten, Weiterspielen, Aufbrechen, Inventar (Tab) und Bild nach qa/pt1/<name>.png
cd /g/Game; I="powershell -NoProfile -File Tools/pt1_in.ps1"
bash Tools/ed60_sa_start.sh
until grep -a -q "Bringing World.*L_AshLobby" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 25
$I -Cmd click -A "640,400"; sleep 6
$I -Cmd click -A "160,277"; sleep 14
$I -Cmd click -A "150,138"
until grep -a -q "Bringing World.*L_AshWorld" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 30
$I -Cmd key -A "{TAB}"; sleep 4; $I -Cmd shot -A "$1"
