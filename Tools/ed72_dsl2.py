import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p,pat in ARGS:
    bp=unreal.load_asset(p)
    gs=bt_dsl.graphs(bp)
    o+="### %s %s\n"%(p,list(gs.keys()))
    for n,g in gs.items():
        d=str(BT.read_graph_dsl(g))
        if any(s.lower() in d.lower() for s in pat):
            ls=[l for l in d.split("\n") if any(s.lower() in l.lower() for s in pat)]
            o+="## %s\n%s\n"%(n,"\n".join(l[:260] for l in ls[:12]))
open(OUT,"w",encoding="utf-8").write(o)
