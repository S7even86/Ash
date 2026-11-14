exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, "")
infos = {k.get_name(): (k, BT.get_node_infos([k])[0]) for k in BT.find_nodes(g, "GetAllWidgetsOfClass")}
pid = {}
o=""
for nm,(k,ai) in infos.items():
    o += "== %s\n" % nm
    for p in list(ai.input_pins)+list(ai.output_pins):
        o += "  pin %s %s -> %s\n" % (p.name, getattr(p,'direction',''), [str(c) for c in p.connected_pins])
open(OUT,"w",encoding="utf-8").write(o)
