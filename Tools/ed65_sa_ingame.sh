#!/bin/bash
# ed65: Standalone starten, Continue -> Lager -> Aufbrechen, bis die Spielwelt steht (nur Eingaben, ohne Bilder).
cd /g/Game; I="powershell -NoProfile -File Tools/ed65_in.ps1"
bash Tools/ed60_sa_start.sh
until grep -a -q "Bringing World.*L_AshLobby" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 22
$I -Cmd click -A "640,400"; sleep 5
$I -Cmd click -A "160,277"; sleep 12
$I -Cmd click -A "150,138"
until grep -a -q "Bringing World.*L_AshWorld" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null; do sleep 4; done; sleep 25
echo imspiel
