import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_LobbyComponent")
for gn in ("CountdownHost", "EventGraph"):
    g = bt_dsl.graphs(bp)[gn]
    alle = BT.find_nodes(g, ""); inf = BT.get_node_infos(alle)
    for k, i in zip(alle, inf):
        if str(i.type_id).endswith("|HostGame") or "|HostGame" in str(i.type_id):
            print("ED50", gn, k.get_name(), [(str(p.name), BT.get_pin_value(p.pin_id) if len(list(p.connected_pins)) == 0 else "<verb>") for p in i.input_pins])
