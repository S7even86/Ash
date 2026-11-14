exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
g = bt_dsl.graphs(bp)["EventGraph"]
vor = len(BT.find_nodes(g, ""))
o="vorher %d\n" % vor
for k in BT.find_nodes(g, ""):
    if k.get_name() in ("K2Node_IfThenElse_3","K2Node_CallArrayFunction_0"):
        BT.delete_node(k)
alle = {k.get_name(): k for k in BT.find_nodes(g, "")}
for qa, geta, mac in (("K2Node_CallFunction_18","K2Node_GetArrayItem_1","K2Node_MacroInstance_1"),("K2Node_CallFunction_24","K2Node_GetArrayItem_2","K2Node_MacroInstance_2")):
    ca = BT.get_node_infos([alle[qa]])[0]; ga = BT.get_node_infos([alle[geta]])[0]
    pos = ca.position
    iv = BT.create_node(g, "Utilities|Array|IsValidIndex", unreal.IntPoint(int(pos.x)+300, int(pos.y)+220))
    ivi = BT.get_node_infos([iv])[0]
    br = BT.get_node_infos([BT.create_node(g, "Utilities|FlowControl|Branch", unreal.IntPoint(int(pos.x)+300, int(pos.y)))])[0]
    o += "iv pins %s\n" % [str(p.name) for p in ivi.input_pins]
    then = next(p for p in ca.output_pins if str(p.name)=="then")
    ziele = list(then.connected_pins); assert len(ziele)==1
    found = next(p for p in ca.output_pins if str(p.name)=="FoundWidgets")
    arr = next(p for p in ivi.input_pins if str(p.name) in ("TargetArray",))
    idx = next(p for p in ivi.input_pins if str(p.name) in ("IndexToTest",))
    res = next(p for p in ivi.output_pins)
    BT.connect_pins(found.pin_id, arr.pin_id)
    BT.set_pin_value(idx.pin_id, "0")
    exe = next(p for p in br.input_pins if str(p.name) in ("execute","exec"))
    cond = next(p for p in br.input_pins if str(p.name)=="Condition")
    tr = next(p for p in br.output_pins if str(p.name)=="then")
    BT.connect_pins(res.pin_id, cond.pin_id)
    BT.break_pins(then.pin_id, ziele[0])
    BT.connect_pins(then.pin_id, exe.pin_id)
    BT.connect_pins(tr.pin_id, ziele[0])
BT.compile_blueprint(bp)
o += "nachher %d\n" % len(BT.find_nodes(g, ""))
open(OUT,"w",encoding="utf-8").write(o)
