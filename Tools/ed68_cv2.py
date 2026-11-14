import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView"); gs=bt_dsl.graphs(bp)
o=str({k:len(BT.find_nodes(g,"")) for k,g in gs.items()})+"\n"
for k in ["UserConstructionScript","EventGraph"]:
    if k in gs: o+="== %s\n%s\n"%(k,BT.read_graph_dsl(gs[k]))
open(OUT,"w",encoding="utf-8").write(o)
