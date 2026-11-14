exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshCharakterServer")
g = bt_dsl.graphs(bp)["SicherungAnlegen"]
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
inf = {k.get_name(): i for k, i in zip(alle, infos)}
assert not any("SicherungIndex" in str(i.type_id) for i in infos), "schon eingebaut"
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
def vorn(i, name):
    c = list(pin(i, name, False).connected_pins); assert len(c) == 1
    return inf[c[0].node.get_name()], c[0]
n44 = inf["K2Node_CallFunction_44"]
ap1, _ = vorn(n44, "Slot")           # Append(Append(Name,"_"),Suffix)
ap2, _ = vorn(ap1, "A")              # Append(Name,"_")
src, srcpin = vorn(ap2, "A")         # Gegenstand mit dem Slot-Namen
print("Quelle:", src.type_id)
then = pin(n44, "then", True); ziele = list(then.connected_pins); assert len(ziele) == 1
pos = n44.position
call = BT.get_node_infos([BT.create_node(g, "CallFunction|SicherungIndex", unreal.IntPoint(int(pos.x) + 300, int(pos.y) + 250))])[0]
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.connect_pins(pin(call, "then", True).pin_id, ziele[0])
BT.connect_pins(srcpin, pin(call, "Slot", False).pin_id)
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(g))[2200:4200])
