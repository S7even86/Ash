exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
g = bt_dsl.graphs(bp)["HmZeitText"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
for k, i in zip(alle, infos):
    for p in i.input_pins:
        v = str(BT.get_pin_value(p.pin_id))
        if "min" in v or "h" == v.strip(): print(k.get_name(), str(p.name), repr(v))
