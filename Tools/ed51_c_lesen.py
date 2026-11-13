import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for p in ("/Game/Ash/Core/Components/BPC_ChatSystem_PlayerControllerComponent", "/Game/Ash/UI/Dialogue/W_Subtitle"):
    bp = unreal.load_asset(p); g = bt_dsl.graphs(bp)["EventGraph"]
    alle = BT.find_nodes(g, ""); inf = BT.get_node_infos(alle)
    idx = {}
    for k, i in zip(alle, inf):
        for pin in list(i.input_pins) + list(i.output_pins):
            idx[pin.pin_id.export_text()] = k.get_name()
    for k, i in zip(alle, inf):
        print("ED51N", p.rsplit("/", 1)[1], k.get_name(), str(i.type_id)[:110])
        for pin in list(i.input_pins) + list(i.output_pins):
            cs = [idx.get(c.export_text(), "?") for c in pin.connected_pins]
            if cs or "Name" in str(pin.name) or "Sender" in str(pin.name):
                print("ED51N     pin", pin.name, "->", cs)
