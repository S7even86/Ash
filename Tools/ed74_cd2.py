# ed74 1: Solo-Aufbruch zaehlt 3-2-1-GO (vorher Zeit 0 = Sofortstart). Option 0 der Auswahl (nur ein Spieler) von 0 auf 3.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshMainMenu"
bp = unreal.load_asset(P)
for gn in ("StartGewaehlt", "NeuesSpiel"):
    g = bt_dsl.graphs(bp)[gn]
    alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
    sel = [i for i in infos if str(i.type_id) == "Utilities|Select"][0]
    o0 = next(p for p in sel.input_pins if str(p.name) == "Option 0")
    nm = list(o0.connected_pins)[0].node.get_name()
    k, i = next((k, i) for k, i in zip(alle, infos) if k.get_name() == nm)
    assert "MakeLiteralInt" in str(i.type_id), i.type_id
    vp = next(p for p in i.input_pins)
    print(gn, nm, "vorher", BT.get_pin_value(vp.pin_id))
    BT.set_pin_value(vp.pin_id, "3")
    print(gn, "nachher", BT.get_pin_value(vp.pin_id))
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(str(BT.read_graph_dsl(bt_dsl.graphs(bp)["StartGewaehlt"]))[-500:])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
