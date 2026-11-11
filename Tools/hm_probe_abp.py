import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_LobbyCharacter")
print("HM-ABP vars", [str(v.name) if hasattr(v, "name") else str(v) for v in BT.list_variables(b)])
for n, g in bt_dsl.graphs(b).items():
    ks = BT.find_nodes(g, "")
    print("HM-ABP graph", n, len(ks))
    if n in ("EventGraph", "BlueprintUpdateAnimation") or "Update" in n:
        for k, i in zip(ks, BT.get_node_infos(ks)):
            print("HM-ABP   ", k.get_name(), str(getattr(i, "type_id", ""))[:90])
