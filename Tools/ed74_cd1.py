exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu")
g = bt_dsl.graphs(bp)["StartGewaehlt"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
sel = [i for i in infos if str(i.type_id) == "Utilities|Select"][0]
o0 = next(p for p in sel.input_pins if str(p.name) == "Option 0")
print(repr(list(o0.connected_pins)))
for k, i in zip(alle, infos):
    if "Literal" in str(i.type_id) or "Int" in k.get_name() or "Math" in str(i.type_id): print(k.get_name(), str(i.type_id), [repr(p.pin_id) for p in i.output_pins][:2])
