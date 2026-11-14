# ed72 Auftrag 2: WBP_AshCharacters.HmDetail setzt KnopfNeu wieder auf aktiv/Deckkraft 1,0 (nach HmGrenze aus HmFuellen). Behebung: HmGrenze hinter beiden Zuruecksetzungen aufrufen.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
g = bt_dsl.graphs(bp)["HmDetail"]
n0 = len(BT.find_nodes(g, ""))
for nm in ("K2Node_CallFunction_194", "K2Node_CallFunction_206"):
    k = next(x for x in BT.find_nodes(g, "") if x.get_name() == nm)
    i = BT.get_node_infos([k])[0]
    then = next(p for p in i.output_pins if str(p.name) == "then")
    ziele = list(then.connected_pins)
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|HmGrenze", unreal.IntPoint(5200, 400 if nm.endswith("194") else 1400))])[0]
    exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")); nthen = next(p for p in neu.output_pins if str(p.name) == "then")
    for z in ziele:
        BT.break_pins(then.pin_id, z)
    BT.connect_pins(then.pin_id, exe.pin_id)
    for z in ziele:
        BT.connect_pins(nthen.pin_id, z)
    print(nm, "Nachfolger", len(ziele))
BT.compile_blueprint(bp)
print("Knoten", n0, "->", len(BT.find_nodes(g, "")))
d = str(BT.read_graph_dsl(g)); print(d.count("HmGrenze"))
