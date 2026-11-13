import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); inf = BT.get_node_infos(alle)
for k, i in zip(alle, inf):
    t = str(i.type_id)
    if "TitelStart" in t or "Append" in t or "Concat" in t:
        print("ED50", k.get_name(), t)
        for p in list(i.input_pins):
            print("ED50    in", p.name, "conn", len(list(p.connected_pins)), "def", BT.get_pin_value(p.pin_id) if len(list(p.connected_pins))==0 else "")
