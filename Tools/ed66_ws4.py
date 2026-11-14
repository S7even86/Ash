exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, "")
s=set()
for k,i in zip(alle, BT.get_node_infos(alle)):
    t=str(i.type_id)
    if any(x in t for x in ("Branch","Length","Greater","IsValidIndex","FlowControl")): s.add(t)
open(OUT,"w",encoding="utf-8").write("\n".join(sorted(s)))
