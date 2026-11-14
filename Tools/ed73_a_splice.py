exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
g = bt_dsl.graphs(bp)["HmEcht"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
nodes = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
def pin(i, name, out=False):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
if any("HmZeitText" in str(i.type_id) for k, i in nodes.values()):
    raise RuntimeError("schon eingehaengt")
k113, i113 = nodes["K2Node_CallFunction_113"]; k22, i22 = nodes["K2Node_VariableGet_22"]
neu_k = BT.create_node(g, "CallFunction|HmZeitText", unreal.IntPoint(int(i113.position.x) + 300, int(i113.position.y) + 300))
ni = BT.get_node_infos([neu_k])[0]
then = pin(i113, "then", True); ziele = list(then.connected_pins); assert len(ziele) == 1
BT.break_pins(then.pin_id, ziele[0]); BT.connect_pins(then.pin_id, pin(ni, "execute").pin_id); BT.connect_pins(pin(ni, "then", True).pin_id, ziele[0])
BT.connect_pins(pin(i22, "KSpielzeit", True).pin_id, pin(ni, "Sek").pin_id)
for nm in ("K2Node_Select_1", "K2Node_Select_2"):
    ks, isel = nodes[nm]
    o1 = pin(isel, "Option 1")
    for c in list(o1.connected_pins):
        BT.break_pins(c, o1.pin_id) if False else None
    for c in list(o1.connected_pins):
        BT.break_pins(o1.pin_id, c)
    BT.connect_pins(pin(ni, "Satz", True).pin_id, o1.pin_id)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0)
print("Fehler", fehler[-3:])
d = str(BT.read_graph_dsl(g)); print(d.count("HmZeitText"))
