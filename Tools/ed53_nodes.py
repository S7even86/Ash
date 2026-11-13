import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSaveRow")
g = BT.get_graph(bp, "HmZustand")
out=[]
for q in ("FrameCount","Frame Count","AccurateRealTime","PlatformTime","EngineStart","RealTimeSeconds","GetGameTimeInSeconds","Now"):
    try:
        r = BT.find_node_types(g, q)
        out.append(q+": "+", ".join(str(getattr(x,"type_id",x)) for x in list(r)[:8]))
    except Exception as e:
        out.append(q+" ERR "+str(e)[:100])
open("H:/ASH/Saved/qa/hm/ed53_nodes.txt","w",encoding="utf-8").write("\n".join(out)); print("ED53-NODES")
