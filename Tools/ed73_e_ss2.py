exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/W_SaveSelector"
bp = unreal.load_asset(P)
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
nodes = {k.get_name(): (k, i) for k, i in zip(alle, infos)}
def pin(i, name, out=False):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
fk, fi = nodes["K2Node_FormatText_3"]
res = pin(fi, "Result", True); settext = list(res.connected_pins); assert len(settext) == 1, settext
# Make-Text-Knoten (an Format angeschlossen) und Zufallszahl-Knoten
mk = [(k, i) for k, i in zip(alle, infos) if "MakeTextfromStringTable" in str(i.type_id)]
assert len(mk) == 1; mk_i = mk[0][1]
rnd = [(k, i) for k, i in zip(alle, infos) if "RandomIntegerInRange" in str(i.type_id)]; assert len(rnd) == 1; rnd_i = rnd[0][1]
BT.break_pins(pin(mk_i, "ReturnValue", True).pin_id, pin(fi, "Format").pin_id)
def mk_node(t, dx):
    k = BT.create_node(g, t, unreal.IntPoint(int(fi.position.x) + dx, int(fi.position.y) + 350))
    return BT.get_node_infos([k])[0]
ts = mk_node("Utilities|String|ToString(Text)", -300)
rp = mk_node("Utilities|String|Replace", -100)
ti = mk_node("Utilities|String|ToString(Integer)", -300)
tt = mk_node("Utilities|Text|ToText(String)", 100)
print([(str(p.name)) for p in rp.input_pins], [(str(p.name)) for p in tt.input_pins])
BT.connect_pins(pin(mk_i, "ReturnValue", True).pin_id, pin(ts, "InText").pin_id)
BT.connect_pins(pin(ts, "ReturnValue", True).pin_id, pin(rp, "SourceString").pin_id)
BT.set_pin_value(pin(rp, "From").pin_id, "{id}")
BT.connect_pins(pin(rnd_i, "ReturnValue", True).pin_id, pin(ti, "InInt").pin_id)
BT.connect_pins(pin(ti, "ReturnValue", True).pin_id, pin(rp, "To").pin_id)
BT.connect_pins(pin(rp, "ReturnValue", True).pin_id, pin(tt, "InString").pin_id)
BT.break_pins(res.pin_id, settext[0])
BT.connect_pins(pin(tt, "ReturnValue", True).pin_id, settext[0])
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
d = str(BT.read_graph_dsl(g)); print([l[:420] for l in d.split("\n") if "default_id" in l][:2])
