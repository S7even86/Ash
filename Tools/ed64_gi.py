import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o = ""
for a in ARGS:
    bp = unreal.load_asset(a)
    for gn, g in bt_dsl.graphs(bp).items():
        alle = BT.find_nodes(g, "")
        if len(alle) > 1500: continue
        for k, i in zip(alle, BT.get_node_infos(alle)):
            t = str(i.type_id)
            if "DoesSaveGameExist" in t or "SicherLaden" in t or "LoadGameFromSlot" in t:
                o += "%s | %s | %s | %s\n" % (a.split("/")[-1], gn, k.get_name(), t[-30:])
open(OUT, "w", encoding="utf-8").write(o); print(o)
