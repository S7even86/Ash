#!/bin/bash
# Aufruf: ed60_run.sh <skript.py> -- ARGS-Python-Ausdruck OUT-Datei : erzeugt Wrapper und startet im Editor
S=$1; shift
W=/g/Game/Tools/_ed60_wrap.py
printf 'ARGS=%s\nOUT=%s\nexec(open("G:/Game/Tools/%s",encoding="utf-8").read())\n' "$1" "'$2'" "$S" > $W
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/_ed60_wrap.py" 300 3
