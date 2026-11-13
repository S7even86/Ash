import unreal, sys, re
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
g=bt_dsl.graphs(bp)["EventGraph"]
alle=BT.find_nodes(g,""); inf=BT.get_node_infos(alle)
for k,i in zip(alle,inf):
    t=str(i.type_id)
    if "Construct" in t: print("ED42 ev",k.get_name(),t)
