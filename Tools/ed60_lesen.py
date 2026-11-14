import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
out=""
for pfad, namen in ARGS:
    bp = unreal.load_asset(pfad); g = bt_dsl.graphs(bp)
    out += "## %s %s\n" % (pfad, list(g.keys()))
    for n in (namen or g.keys()):
        if n in g:
            out += "-- %s\n%s\n" % (n, str(BT.read_graph_dsl(g[n])))
open(OUT, "w", encoding="utf-8").write(out); print("ok", len(out))
