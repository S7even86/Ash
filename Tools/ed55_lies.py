import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
P, NAMEN, OUT = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
bp = unreal.load_asset(P); gs = bt_dsl.graphs(bp)
open("H:/ASH/Saved/qa/hm/" + OUT, "w", encoding="utf-8").write("\n\n".join(str(BT.read_graph_dsl(gs[n if n in gs else n.replace("_", " ")])) for n in NAMEN))
print("ED55-LIES ok")
