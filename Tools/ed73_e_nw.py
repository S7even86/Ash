# ed73 Befund 29: Standardname der neuen Welt folgt der Sprache ("New World 5"/"Neue Welt 5" statt fest "Welt 5"). NeuName(Zahl) holt hm.nw.default aus ST_AshUI.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshMainMenu"
bp = unreal.load_asset(P)
CODE = '''(fn NeuName (Zahl)
  (bind _e (Class|BFLAshMenuDaten|Fmt "hm.nw.default" Zahl))
  (return (Utilities|String|ToString(Text) _e)))'''
bt_dsl.ensure_fn(bp, "NeuName", (("Zahl", "string"), ("Name", "string", "out")))
print(schreibe(bp, "NeuName", CODE, params=(("Zahl", "string"), ("Name", "string", "out")), muss=("hm.nw.default",)))
g = bt_dsl.graphs(bp)["NeuesSpiel"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
nodes = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
if any("NeuName" in str(i.type_id) for k, i in nodes.values()): raise RuntimeError("schon eingehaengt")
def pin(i, name, out=False):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
k1, i1 = nodes["K2Node_Message_1"]; k5, i5 = nodes["K2Node_CallFunction_5"]; k7, i7 = nodes["K2Node_CallFunction_7"]
neu_k = BT.create_node(g, "CallFunction|NeuName", unreal.IntPoint(int(i1.position.x) - 300, int(i1.position.y) + 300))
ni = BT.get_node_infos([neu_k])[0]
ex = pin(i1, "execute"); vor = list(ex.connected_pins); assert len(vor) == 1
BT.break_pins(vor[0], ex.pin_id)
BT.connect_pins(vor[0], pin(ni, "execute").pin_id); BT.connect_pins(pin(ni, "then", True).pin_id, ex.pin_id)
BT.connect_pins(pin(i5, "ReturnValue", True).pin_id, pin(ni, "Zahl").pin_id)
ins = pin(i7, "InString")
for c in list(ins.connected_pins): BT.break_pins(c, ins.pin_id)
BT.connect_pins(pin(ni, "Name", True).pin_id, ins.pin_id)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(str(BT.read_graph_dsl(g))[:900])
