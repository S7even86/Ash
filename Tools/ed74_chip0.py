exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager")
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
for k, i in zip(alle, infos):
    if "Chip" in str(i.type_id) or "Chip" in k.get_name(): print(k.get_name(), str(i.type_id))
print(len(alle), bp.get_name(), [n for n in bt_dsl.graphs(bp)][:30])
