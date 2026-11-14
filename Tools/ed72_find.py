import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p,pat in ARGS:
    bp=unreal.load_asset(p)
    for n,g in bt_dsl.graphs(bp).items():
        d=str(BT.read_graph_dsl(g))
        if any(s in d for s in pat):
            lines=[l for l in d.split("\n") if any(s in l for s in pat)]
            o+="## %s :: %s\n%s\n"%(p.split("/")[-1],n,"\n".join(l[:300] for l in lines[:6]))
open(OUT,"w",encoding="utf-8").write(o)
