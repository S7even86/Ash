exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshSettings"
bp = unreal.load_asset(P)
def pin(i, name, out=False):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
# 1) OffenEintragen: am Ende UebernehmenFarbe(bool von SetIsEnabled)
g = bt_dsl.graphs(bp)["OffenEintragen"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
se = [(k, i) for k, i in zip(alle, infos) if "SetIsEnabled" in str(i.type_id)]; assert len(se) == 1
op = [(k, i) for k, i in zip(alle, infos) if "SetRenderOpacity" in str(i.type_id)]; assert len(op) == 1
ki, ii = op[0]
then = pin(ii, "then", True); assert len(list(then.connected_pins)) == 0
quelle = [p for p in se[0][1].input_pins if str(p.name) not in ("execute", "self")]
bq = next(p for p in quelle if str(p.type_id).lower().startswith("bool"))
src = list(bq.connected_pins); assert len(src) == 1, src
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|UebernehmenFarbe", unreal.IntPoint(int(ii.position.x) + 400, int(ii.position.y)))])[0]
BT.connect_pins(then.pin_id, pin(neu, "execute").pin_id)
BT.connect_pins(src[0], pin(neu, "An").pin_id)
# 2) AllesUebernehmen: nach SetRenderOpacity UebernehmenFarbe(false)
g2 = bt_dsl.graphs(bp)["AllesUebernehmen"]
d, dsl = bt_dsl.hook_after(g2, "SetRenderOpacity", "CallFunction|UebernehmenFarbe", pos=(5200, 400))
# 3) Standard: weisse Schrift (ausgegraut) im Widget
t = w_(P, "KnopfUebernehmenText")
t.set_editor_property("color_and_opacity", unreal.SlateColor(unreal.LinearColor(1, 1, 1, 1)))
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(str(BT.read_graph_dsl(g))[-500:]); print(dsl[-400:])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
