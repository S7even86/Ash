import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance"); g = bt_dsl.graphs(bp)["EventGraph"]
ns = BT.find_nodes(g, ""); out = []
for n, i in zip(ns, BT.get_node_infos(ns)):
    if "SwitchonENetworkFailure" in str(i.type_id) or str(i.type_id).endswith("|HmVersionFehler"):
        out.append(n.get_name() + " " + str(i.type_id))
        for p in list(i.input_pins) + list(i.output_pins):
            if len(p.connected_pins):
                out.append(f"   {p.name} -> {len(p.connected_pins)}")
open("H:/ASH/Saved/qa/hm/ed54_probe2.txt", "w", encoding="utf-8").write(chr(10).join(out)); print("ED54-P2")
