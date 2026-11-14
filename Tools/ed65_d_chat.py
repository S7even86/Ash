# ed65 Befund 24: Chat-Widget-Aufruf in CLIENT Receive Chat Message nur bei gueltigem Widget (IsValid dazwischen).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_ChatSystem_PlayerControllerComponent")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, "")
infos = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
msg_k, msg_i = infos["K2Node_Message_0"]
add_k, add_i = infos["K2Node_CallFunction_25"]
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
then = pin(msg_i, "then", True)
ziele = list(then.connected_pins)
assert len(ziele) == 1
pos = msg_i.position
neu_k = BT.create_node(g, "Utilities|IsValid", unreal.IntPoint(int(pos.x) + 300, int(pos.y) + 120))
neu = BT.get_node_infos([neu_k])[0]
names_in = [str(p.name) for p in neu.input_pins]; names_out = [str(p.name) for p in neu.output_pins]
exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
obj = next(p for p in neu.input_pins if str(p.name) in ("Input Object", "Object", "InputObject"))
valid = next(p for p in neu.output_pins if str(p.name) == "Is Valid")
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, exe.pin_id)
BT.connect_pins(valid.pin_id, ziele[0])
BT.connect_pins(pin(msg_i, "Chat Widget Reference", True).pin_id, obj.pin_id)
BT.compile_blueprint(bp)
print(names_in, names_out)
print(BT.read_graph_dsl(g))
