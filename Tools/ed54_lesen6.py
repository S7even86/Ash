import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_LobbyComponent"); gs = bt_dsl.graphs(bp); out = []
L = str(BT.read_graph_dsl(gs["EventGraph"])).splitlines()
for i, z in enumerate(L):
    if z.startswith("(event") and "OnHosted" in z:
        out.append(chr(10).join(x[:300] for x in L[i: i + 20]))
open("H:/ASH/Saved/qa/hm/ed54_lesen6.txt", "w", encoding="utf-8").write(chr(10).join(out)); print("ED54-L6", len(out))
