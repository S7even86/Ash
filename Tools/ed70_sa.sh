#!/bin/bash
# ed70: Standalone (1280x720): Start, Weiterspielen, Aufbrechen, Inventar (Tab) mit Bildern kurz nach dem Oeffnen (a) und spaeter (b)
cd /g/Game
I="powershell -NoProfile -File Tools/ed70_in.ps1"
bash Tools/ed60_sa_start.sh
until grep -a -q "Bringing World.*L_AshStart" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 30
$I -Cmd click -A "640,400"; sleep 14
$I -Cmd click -A "160,277"; sleep 28
$I -Cmd click -A "150,138"
until grep -a -q "Bringing World.*L_AshWorld" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 40
$I -Cmd key -A "{TAB}"; sleep 2; $I -Cmd shot -A inv2_a; sleep 6; $I -Cmd shot -A inv2_b
echo imspiel
