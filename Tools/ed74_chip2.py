# ed74 4 (Korrektur): ChipCodeText wurde ausgesiebt (Exec-Pin offen) -> Aufruf in die Exec-Kette vor SetText haengen.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshLager"
bp = unreal.load_asset(P)
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
def pin(i, name, out=False): return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
cf = [(k, i) for k, i in zip(alle, infos) if str(i.type_id) == "|ChipCodeText"]
assert len(cf) == 1
ck, ci = cf[0]
assert len(list(pin(ci, "execute").connected_pins)) == 0
# SetText-Knoten, dessen Text von ToText_12 kommt
tt = next(k for k in alle if k.get_name() == "K2Node_CallFunction_12")
st = None
for k, i in zip(alle, infos):
    if "SetText" in str(i.type_id):
        for p in i.input_pins:
            if any(c.node.get_name() == "K2Node_CallFunction_12" for c in p.connected_pins): st = (k, i)
assert st
sk, si = st
ex = pin(si, "execute"); vor = list(ex.connected_pins); assert len(vor) == 1
BT.break_pins(vor[0], ex.pin_id)
BT.connect_pins(vor[0], pin(ci, "execute").pin_id)
BT.connect_pins(pin(ci, "then", True).pin_id, ex.pin_id)
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
d = str(BT.read_graph_dsl(g)); i0 = d.find("ChipCodeText"); print(d[i0 - 400:i0 + 300])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
