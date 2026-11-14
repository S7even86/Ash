import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset(ARGS[0]); o=""
for n,g in bt_dsl.graphs(bp).items():
    ks=BT.find_nodes(g,"")
    for k,i in zip(ks,BT.get_node_infos(ks)):
        t=str(i.type_id)
        if any(w in t for w in ARGS[1]): o+="%s | %s | %s\n"%(n,k.get_name(),t)
open(OUT,"w").write(o); print(o[:3000])
