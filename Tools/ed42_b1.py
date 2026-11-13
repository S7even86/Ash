import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
gs=bt_dsl.graphs(bp)
for n in ["EventGraph","Zeigen"]:
    print("ED42",n,str(BT.read_graph_dsl(gs[n])).replace(chr(10)," | ")[:2800])
b2=unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient")
print("ED42 sd",str(BT.read_graph_dsl(bt_dsl.graphs(b2)["SitzungDaten"])).replace(chr(10)," | ")[:1500])
