exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
g = bt_dsl.graphs(bp).get("HmEchtNeu")
o=""
for c in ARGS:
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name(): BT.delete_node(k)
    try:
        r = BT.write_graph_dsl(g, c)
    except Exception as e:
        r = "EXC "+str(e)[:800]
    o += "---\n"+c[:200]+"\n=> "+repr(r)[:800]+"\n"+str(BT.read_graph_dsl(g))[:600]+"\n"
open(OUT,"w",encoding="utf-8").write(o)
