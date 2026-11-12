import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed28_lib; importlib.reload(ed28_lib)
from ed28_lib import *
for fn in ("FigurLaden","FigurSpeichern","OnRep_AshFigurCode","FigurAugenBegrenzen"):
    b, g, by = load(fn)
    dump(by, f"H:/ASH/Saved/qa/hm/ed28_g_{fn}.txt")
    print("ED28", fn, len(by))
b, g, by = load("FigurAnwenden")
dump({n:v for n,v in by.items() if n in ("K2Node_VariableSet_1",)}, "H:/ASH/Saved/qa/hm/ed28_g_set1.txt")
