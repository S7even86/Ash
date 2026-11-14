import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset(ARGS[0]); g = bt_dsl.graphs(bp)["EventGraph"]
o=""
for k in BT.find_nodes(g, ""):
    i = BT.get_node_infos([k])[0]
    t=str(i.type_id)
    if "PlayerComponent" in t or "Character" in t or "BeginPlay" in t or "IsValid" in t:
        o += "%s | %s | %s,%s\n"%(k.get_name(),t,i.position.x,i.position.y)
open(OUT,"w",encoding="utf-8").write(o); print("ok",len(o))
