import sys, unreal, re
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
pat=re.compile(ARGS[0],re.I)
for p in ARGS[1:]:
    bp=unreal.load_asset(p); gs=bt_dsl.graphs(bp)
    for k,g in gs.items():
        try: t=BT.read_graph_dsl(g)
        except Exception as e: continue
        if pat.search(t):
            o+="== %s : %s\n"%(p,k)
            for l in t.split("\n"):
                if pat.search(l): o+="   "+l[:3000]+"\n"
open(OUT,"w",encoding="utf-8").write(o)
