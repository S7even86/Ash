#!/bin/bash
# ed71: Standalone bis ins Lager, Bild <name>_lager. Aufruf: ed71_lager.sh <name>; danach ed60_sa_stop.sh
cd /g/Game; I="powershell -NoProfile -File Tools/ed71_in.ps1"
bash Tools/ed60_sa_start.sh
until grep -a -q "Bringing World.*L_AshStart" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null && [ $(stat -c %Y /h/ASH/Saved/Logs/Ash_2.log) -ge $(date +%s -d '-20 seconds') ]; do sleep 3; done; sleep 22
$I -Cmd click -A "640,400"; sleep 8
$I -Cmd click -A "160,277"; sleep 25
$I -Cmd shot -A ${1}_lager
