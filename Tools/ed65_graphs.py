import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p in ARGS:
    bp = unreal.load_asset(p)
    o += "## %s\n" % p
    for n,g in bt_dsl.graphs(bp).items():
        o += "%s %d\n" % (n, len(BT.find_nodes(g,"")))
open(OUT,"w",encoding="utf-8").write(o)
