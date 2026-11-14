#!/bin/bash
# pt3: Kurzbefehle  c x,y | k Tasten | s Name | w Sek
P="powershell -NoProfile -File G:/Game/Tools/pt3_in.ps1"
case $1 in c) $P -Cmd click -A "$2";; k) $P -Cmd key -A "$2";; s) $P -Cmd shot -A "$2";; w) sleep $2;; h) $P -Cmd hold -A "$2";; t) $P -Cmd turn -A "$2";; m) $P -Cmd move -A "$2";; esac
