import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Inventory")
gs = bt_dsl.graphs(bp)
o = "\n".join(gs.keys())+"\n"
for n in gs:
    if "ItemData" in n.replace(" ","") and "ID" in n:
        o += "#### %s\n%s\n" % (n, BT.read_graph_dsl(gs[n]))
open(OUT,"w",encoding="utf-8").write(o)
