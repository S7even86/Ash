import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSaveWindow")
g = BT.list_graphs(bp)[0]
o=""
for q in ARGS:
    r = BT.find_node_types(g, q)
    o += "## %s\n%s\n" % (q, "\n".join(str(x)[:100] for x in list(r)[:10]))
open(OUT,"w",encoding="utf-8").write(o)
