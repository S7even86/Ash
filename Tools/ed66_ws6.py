exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
g = bt_dsl.graphs(bp)["EventGraph"]
o=""
for k in BT.find_nodes(g, ""):
    i = BT.get_node_infos([k])[0]
    t = str(i.type_id)
    if t in ("Utilities|Array|IsValidIndex","Utilities|FlowControl|Branch") :
        o += "%s %s in=%s out=%s\n" % (k.get_name(), t, [str(p.name) for p in i.input_pins], [str(p.name) for p in i.output_pins])
open(OUT,"w",encoding="utf-8").write(o)
