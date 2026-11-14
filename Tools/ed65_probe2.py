exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSaveWindow")
g = bt_dsl.graphs(bp)["Detail"]
i = BT.get_node_type_pins(g, "Utilities|Struct|BreakSSaveSelectorData")
o = "\n".join("%s %s" % (p.type_id, p.name) for p in i.output_pins)
open(OUT,"w",encoding="utf-8").write(o)
