# ed65 Befund 24: SaveWindow EventConstruct: Array-Get(0) auf GetAllWidgetsOfClass nur wenn Index 0 gueltig (Branch + IsValidIndex).
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSaveWindow")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, "")
inf = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
ga_k, ga_i = inf["K2Node_CallFunction_50"]; set_k, set_i = inf["K2Node_VariableSet_6"]; get_k, get_i = inf["K2Node_GetArrayItem_3"]
then = pin(ga_i, "then", True)
ziele = list(then.connected_pins)
assert len(ziele) == 1
pos = ga_i.position
br = BT.get_node_infos([BT.create_node(g, "Utilities|FlowControl|Branch", unreal.IntPoint(int(pos.x) + 250, int(pos.y) - 120))])[0]
iv = BT.get_node_infos([BT.create_node(g, "Utilities|Array|IsValidIndex", unreal.IntPoint(int(pos.x) + 250, int(pos.y) - 240))])[0]
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, pin(br, "execute", False).pin_id)
BT.connect_pins(pin(br, "then", True).pin_id, ziele[0])                       # then -> SetLobby
nxt = list(pin(set_i, "then", True).connected_pins)[0]                          # weiter wie bisher
BT.connect_pins(pin(br, "else", True).pin_id, nxt)
BT.connect_pins(pin(ga_i, "FoundWidgets", True).pin_id, pin(iv, "TargetArray", False).pin_id)
BT.set_pin_value(pin(iv, "IndexToTest", False).pin_id, "0")
BT.connect_pins(pin(iv, "ReturnValue", True).pin_id, pin(br, "Condition", False).pin_id)
BT.compile_blueprint(bp)
print("ok")
