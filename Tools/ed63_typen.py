import sys, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset(ARGS[0]); g=BT.list_graphs(bp)[0]
o=""
for q in ARGS[1:]:
    r=BT.find_node_types(g,q)
    o+="## %s\n"%q+"\n".join(str(x)[:300] for x in list(r)[:25])+"\n"
open(OUT,"w",encoding="utf-8").write(o); print("ok")
