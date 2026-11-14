import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for p in ARGS:
    bp=unreal.load_asset(p); gs=bt_dsl.graphs(bp)
    o+="### %s %s\n"%(p,{k:len(BT.find_nodes(g,"")) for k,g in gs.items()})
open(OUT,"w",encoding="utf-8").write(o)
