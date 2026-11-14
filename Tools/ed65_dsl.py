import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for a in ARGS:
    p,n = a.split("::")
    bp = unreal.load_asset(p); gs = bt_dsl.graphs(bp)
    o += "##### %s %s\n%s\n" % (p.rsplit("/",1)[1], n, BT.read_graph_dsl(gs[n]))
open(OUT,"w",encoding="utf-8").write(o)
