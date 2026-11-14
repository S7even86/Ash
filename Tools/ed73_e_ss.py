# ed73 Befund 29 (alter Welt-Anlegen-Dialog W_SaveSelector): Vorgabetext "My New Save {id}" kommt jetzt aus ST_AshUI (hm.nw.default_id).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/W_SaveSelector"
bp = unreal.load_asset(P)
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
o = ""
treffer = []
for k, i in zip(alle, infos):
    if "FormatText" in str(i.type_id):
        fp = next(p for p in i.input_pins if str(p.name) == "Format")
        v = str(BT.get_pin_value(fp.pin_id))
        o += "%s %s %s\n" % (k.get_name(), [str(p.name) for p in i.input_pins], v[:120])
        if "My New Save" in v: treffer.append((k, i, fp))
print(o)
assert len(treffer) == 1
k, i, fp = treffer[0]
nk = BT.create_node(g, "Utilities|Text|MakeTextfromStringTable(Advanced)", unreal.IntPoint(int(i.position.x) - 500, int(i.position.y) + 200))
ni = BT.get_node_infos([nk])[0]
print([ (str(p.name), str(p.type_id)) for p in ni.input_pins], [(str(p.name), str(p.type_id)) for p in ni.output_pins])
BT.set_pin_value(next(p for p in ni.input_pins if str(p.name) == "TableId").pin_id, "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI")
BT.set_pin_value(next(p for p in ni.input_pins if str(p.name) == "Key").pin_id, "hm.nw.default_id")
BT.connect_pins(next(p for p in ni.output_pins if str(p.name) == "ReturnValue").pin_id, fp.pin_id)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
d = str(BT.read_graph_dsl(g)); print([l for l in d.split("\n") if "default_id" in l][:2])
