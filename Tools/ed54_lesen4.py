import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyController"); g = bt_dsl.graphs(bp)["EventGraph"]
L = str(BT.read_graph_dsl(g)).splitlines(); out = []; seen = set()
for z in L:
    if ("AddOrModifyExtraSettings" in z or "CreateAdvancedSession" in z) and z not in seen:
        seen.add(z); out.append(z.strip())
open("H:/ASH/Saved/qa/hm/ed54_lesen4.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED54-L4")
