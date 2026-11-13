import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
out=[]
for p in sys.argv[1:]:
    bp = unreal.load_asset(p); gs = bt_dsl.graphs(bp)
    out.append(p+" GRAPHEN "+", ".join(gs.keys()))
open("H:/ASH/Saved/qa/hm/ed53_liste.txt","w",encoding="utf-8").write("\n".join(out)); print("ED53-LISTE")
