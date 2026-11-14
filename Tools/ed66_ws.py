exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
o=""
for n,g in bt_dsl.graphs(bp).items():
    ks = BT.find_nodes(g, "GetAllWidgetsOfClass")
    if ks:
        o += "## %s: %d\n" % (n, len(ks))
        for k in ks:
            ai = BT.get_node_infos([k])[0]
            o += "  %s pos=%s,%s\n" % (k.get_name(), ai.position.x, ai.position.y)
open(OUT,"w",encoding="utf-8").write(o)
