import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettingRow")
g = bt_dsl.graphs(bp)["SonderSchreiben"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
cs = [(k, i) for k, i in zip(alle, infos) if str(getattr(i, "type_id", "")) == "|BildrateJetzt"]
print(len(cs))
alt = [(k, i) for k, i in cs if not list(pin(i, "I", False).connected_pins)]
assert len(alt) == 1
k, i = alt[0]
ein = list(pin(i, "execute", False).connected_pins); aus = list(pin(i, "then", True).connected_pins)
assert len(ein) == 1 and len(aus) == 1
BT.break_pins(ein[0], pin(i, "execute", False).pin_id) if False else None
vor = ein[0]; nach = aus[0]
BT.break_pins(vor, pin(i, "execute", False).pin_id)
BT.break_pins(pin(i, "then", True).pin_id, nach)
BT.connect_pins(vor, nach)
BT.delete_node(k)
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(g))[:300])
