exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshNewWorld")
g = bt_dsl.graphs(bp)["HmStdName"]
o=""
for k,i in zip(BT.find_nodes(g,""),BT.get_node_infos(BT.find_nodes(g,""))):
    if "ForLoop" in str(i.type_id):
        for p in i.input_pins: o+="in %s -> %s\n"%(p.name,[str(c)[-40:] for c in p.connected_pins])
        for p in i.output_pins: o+="out %s -> %s\n"%(p.name,len(list(p.connected_pins)))
open(OUT,"w",encoding="utf-8").write(o)
