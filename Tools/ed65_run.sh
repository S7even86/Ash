#!/bin/bash
# Aufruf: ed65_run.sh <skript.py> "<ARGS-Python-Ausdruck>" <OUT>  (nur Editor-Knoten, auch wenn ein Standalone laeuft)
printf 'import unreal\nif not hasattr(unreal, "ToolsetRegistry"): raise RuntimeError("ED65_NICHT_EDITOR")\nARGS=%s\nOUT="%s"\nexec(open("G:/Game/Tools/%s",encoding="utf-8").read())\n' "$2" "$3" "$1" > /g/Game/Tools/_ed65_wrap.py
"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I /g/Game/Tools/ed65_ue.py "G:/Game/Tools/_ed65_wrap.py"
