import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSaveWindow")
o=""
for gn in ("EventGraph","OnKeyDown"):
    g = bt_dsl.graphs(bp)[gn]
    for q in ARGS:
        o += "## %s %s\n%s\n" % (gn, q, "\n".join(str(x)[:120] for x in list(BT.find_node_types(g, q))[:8]))
open(OUT,"w",encoding="utf-8").write(o)
