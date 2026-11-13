import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_LobbyComponent"); gs = bt_dsl.graphs(bp); out = []
out.append(";;;; CountdownHost\n" + str(BT.read_graph_dsl(gs["CountdownHost"])))
L = str(BT.read_graph_dsl(gs["EventGraph"])).splitlines()
for i, z in enumerate(L):
    if "HostGame" in z or "RetriggerableDelay" in z or "Delay" in z:
        out.append(f";;;; EventGraph Z{i}\n" + "\n".join(x[:300] for x in L[max(0, i - 6): i + 14]))
open("H:/ASH/Saved/qa/hm/ed54_lesen5.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED54-L5")
