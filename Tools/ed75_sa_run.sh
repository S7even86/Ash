#!/bin/bash
# ed75: Skript im Standalone-Spiel ausfuehren. Aufruf: ed75_sa_run.sh <skript.py> -> Ausgabe stdout (OUT=ui75/_sa_out.txt)
S=$1
W=/g/Game/Tools/_ed75_sawrap.py
printf 'import unreal\nif hasattr(unreal, "ToolsetRegistry"): raise RuntimeError("ED75_EDITOR")\nOUT="H:/ASH/Saved/qa/ui75/_sa_out.txt"\nexec(open(%s,encoding="utf-8").read())\nprint(open(OUT,encoding="utf-8").read() if __import__("os").path.exists(OUT) else "")\n' "'$S'" > $W
rm -f /h/ASH/Saved/qa/ui75/_sa_out.txt
python G:/Game/Tools/ed75_ue_sa.py "G:/Game/Tools/_ed75_sawrap.py"
