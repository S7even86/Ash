exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettings")
g = bt_dsl.graphs(bp)["EventGraph"]
o=""
alle = BT.find_nodes(g, "")
for k in alle:
    if k.get_name() in ("K2Node_GetArrayItem_1","K2Node_GetArrayItem_2","K2Node_MacroInstance_1","K2Node_MacroInstance_2"):
        ai = BT.get_node_infos([k])[0]
        o += "== %s %s\n" % (k.get_name(), ai.type_id)
        for p in list(ai.input_pins)+list(ai.output_pins):
            o += "  %s = %s -> %s\n" % (p.name, getattr(p,'default_value',''), [str(c)[str(c).find('EventGraph.')+11:][:45] for c in p.connected_pins])
open(OUT,"w",encoding="utf-8").write(o)
