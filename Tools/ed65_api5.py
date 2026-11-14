import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSettingRow")
g = bt_dsl.graphs(bp)["Setzen"]
o=""
for q in ARGS:
    o += "## %s\n%s\n" % (q, "\n".join(str(x)[:120] for x in list(BT.find_node_types(g, q))[:10]))
for t in ("Utilities|Array|AddUnique",):
    try:
        i = BT.get_node_type_pins(g, t)
        o += t + " in: %s out: %s\n" % ([str(p.name) for p in i.input_pins], [str(p.name) for p in i.output_pins])
    except Exception as e: o += "ERR %s\n" % e
open(OUT,"w",encoding="utf-8").write(o)
