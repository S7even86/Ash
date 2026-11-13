import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
out = []
for p in sys.argv[1:]:
    bp = unreal.load_asset(p); gs = bt_dsl.graphs(bp)
    out.append(p + ": " + ", ".join(f"{k}({len(BT.find_nodes(g, ''))})" for k, g in gs.items()))
open("H:/ASH/Saved/qa/hm/ed54_graphs.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED54-GRAPHS")
