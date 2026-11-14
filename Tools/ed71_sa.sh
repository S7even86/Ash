#!/bin/bash
# ed71: Standalone Start -> Weiterspielen -> Lager (Bild) -> Aufbrechen -> Welt -> Inventar (Tab) erstes Oeffnen (Bilder). Aufruf: ed71_sa.sh <name>; danach ed60_sa_stop.sh
cd /g/Game; I="powershell -NoProfile -File Tools/ed71_in.ps1"
bash Tools/ed60_sa_start.sh
until grep -a -q "Bringing World.*L_AshStart" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null && [ $(stat -c %Y /h/ASH/Saved/Logs/Ash_2.log) -ge $(date +%s -d '-20 seconds') ]; do sleep 3; done; sleep 22
$I -Cmd click -A "640,400"; sleep 8
$I -Cmd click -A "160,277"; sleep 25
$I -Cmd shot -A ${1}_lager
$I -Cmd click -A "150,138"
until grep -a -q "Bringing World.*L_AshWorld" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 40
$I -Cmd key -A "{TAB}"; sleep 3; $I -Cmd shot -A ${1}_inv_a; sleep 5; $I -Cmd shot -A ${1}_inv_b
echo imspiel
