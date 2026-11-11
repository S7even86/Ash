import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
for n, g in bt_dsl.graphs(b).items():
    ks = BT.find_nodes(g, "")
    for k, i in zip(ks, BT.get_node_infos(ks)):
        t = str(getattr(i, "type_id", ""))
        if "Leader" in t or "LeaderPose" in k.get_name() or "SetMasterPose" in t:
            print("HM-LEADER", n, k.get_name(), t)
print("HM-LEADER graphs", list(bt_dsl.graphs(b).keys()))
