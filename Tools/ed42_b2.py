import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
g=bt_dsl.graphs(bp)["HmErkunden"]
for t in ["SetTimerby","ClearTimer","ClearandInvalidate","IsTimerActive","Utilities|Time","ClampFloat","FClamp","Math|Float|Clamp","Math|Float|Min","FloatMin","GetUnpausedTimeSeconds","GetRealTimeSeconds","Lerp"]:
    print("ED42",t,[str(getattr(x,'type_id',x)) for x in BT.find_node_types(g,t) if "Constraint" not in str(getattr(x,'type_id',x))][:8])
print("ED42 docs",str(BT.get_graph_dsl_docs())[:200])
