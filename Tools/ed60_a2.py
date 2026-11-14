import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshCharakterServer"); g = bt_dsl.graphs(bp)["SicherungAnlegen"]
n0 = len(BT.find_nodes(g, ""))
ns = {n.get_name(): n for n in BT.find_nodes(g, "")}
i = BT.get_node_infos([ns["K2Node_IfThenElse_0"]])[0]
c = [p for p in i.input_pins if str(p.name) == "Condition"][0]
BT.break_pins(list(c.connected_pins)[0], c.pin_id); BT.set_pin_value(c.pin_id, "false")
i = BT.get_node_infos([ns["K2Node_IfThenElse_0"]])[0]
c = [p for p in i.input_pins if str(p.name) == "Condition"][0]
print("nach break", list(c.connected_pins), getattr(c, "value", None), "knoten", n0)
BT.compile_blueprint(bp, True)
print(str(BT.read_graph_dsl(g))[:1500])
