import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
a = sys.argv[1:]
bp = unreal.load_asset(a[0]); gs = bt_dsl.graphs(bp)
out = []
for n in a[1:]:
    out.append(f";;;; {n}\n" + str(BT.read_graph_dsl(gs[n])))
open("H:/ASH/Saved/qa/hm/ed53_lesen.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED53-LESEN")
