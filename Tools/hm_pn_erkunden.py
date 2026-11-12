# Nur lesen: Nachbarn des GetPlayerName-Knotens in BPC_PlayerComponent.EventGraph
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import bt_dsl
b = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent")
g = bt_dsl.graphs(b)["EventGraph"]
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
byname = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
k, i = byname["K2Node_CallFunction_60"]
for p in list(i.input_pins) + list(i.output_pins):
    print("PN pin", p.name, "id", p.pin_id)
    for c in p.connected_pins:
        print("PN    ->", c)
for n, (k2, i2) in byname.items():
    for p in list(i2.input_pins):
        for c in p.connected_pins:
            if "CallFunction_60" in str(c):
                print("PN ziel", n, i2.type_id, p.name)
