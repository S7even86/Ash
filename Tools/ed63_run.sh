#!/bin/bash
# Aufruf: ed63_run.sh <skript.py> <argsdatei mit Python-Ausdruck> <OUT>
printf 'ARGS=eval(open("%s",encoding="utf-8").read())\nOUT="%s"\nexec(open("G:/Game/Tools/%s",encoding="utf-8").read())\n' "$2" "$3" "$1" > /g/Game/Tools/_ed63_wrap.py
/g/Game/Tools/hm_ue.sh "G:/Game/Tools/_ed63_wrap.py" 300 3
