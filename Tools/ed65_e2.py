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
ga = inf["K2Node_CallFunction_50"][1]; iv = inf["K2Node_CallArrayFunction_0"][1]; br = inf["K2Node_IfThenElse_0"][1]
BT.connect_pins(pin(ga, "FoundWidgets", True).pin_id, pin(iv, "TargetArray", False).pin_id)
BT.set_pin_value(pin(iv, "IndexToTest", False).pin_id, "0")
BT.connect_pins(pin(iv, "ReturnValue", True).pin_id, pin(br, "Condition", False).pin_id)
BT.compile_blueprint(bp)
print("ok")
