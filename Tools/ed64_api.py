import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
out = ""
for q in ARGS:
    try:
        bp = unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten")
        g = BT.list_graphs(bp)[0]; r = BT.find_node_types(g, q)
        out += "## %s\n%s\n" % (q, "\n".join(str(x)[:160] for x in list(r)[:25]))
    except Exception as e:
        out += "ERR %s %s\n" % (q, e)

open(OUT, "w", encoding="utf-8").write(out)
