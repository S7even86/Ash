import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p in ["/Game/Ash/UI/W_ArmorPanel"]:
    bp=unreal.load_asset(p)
    gs=bt_dsl.graphs(bp)
    o+="## %s: %s\n"%(p, {k:len(str(BT.read_graph_dsl(v))) for k,v in gs.items()})
    for k,v in gs.items():
        d=str(BT.read_graph_dsl(v))
        if len(d)<6000: o+="\n== %s\n%s\n"%(k,d)
open(OUT,"w",encoding="utf-8").write(o)
