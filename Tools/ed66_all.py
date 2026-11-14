import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/W_Inventory")
gs = bt_dsl.graphs(bp)
o=""
for n,g in gs.items():
    d = BT.read_graph_dsl(g)
    if "HoverName" in d or "Hover Details" in d or "UpdateHoverDetails" in d:
        o += "#### %s\n%s\n" % (n, d[:3000])
open(OUT,"w",encoding="utf-8").write(o)
