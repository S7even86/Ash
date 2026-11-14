#!/bin/bash
# ed71: Skript im Editor ausfuehren. Aufruf: ed71_run.sh <skript.py> [ARGS-JSON] -> Ausgabe stdout
S=$1; A=${2:-[]}
W=/g/Game/Tools/_ed75_wrap.py
printf 'import unreal, json\nif not hasattr(unreal, "ToolsetRegistry"): raise RuntimeError("ED65_NICHT_EDITOR")\nARGS=json.loads(%s)\nOUT="H:/ASH/Saved/qa/ui75/_out.txt"\nexec(open(%s,encoding="utf-8").read())\nprint(open(OUT,encoding="utf-8").read() if __import__("os").path.exists(OUT) else "")\n' "$(python -c 'import json,sys;print(repr(sys.argv[1]))' "$A")" "$(python -c 'import json,sys;print(repr(sys.argv[1]))' "$S")" > $W
rm -f /h/ASH/Saved/qa/ui75/_out.txt; mkdir -p /h/ASH/Saved/qa/ui75
python G:/Game/Tools/ed65_ue.py "G:/Game/Tools/_ed75_wrap.py"
