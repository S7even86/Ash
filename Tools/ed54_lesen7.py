import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/W_LobbyMenu"); gs = bt_dsl.graphs(bp)
print("ED54-L7 graphs", list(gs))
L = str(BT.read_graph_dsl(gs["EventGraph"])).splitlines()
for i, z in enumerate(L):
    if "OnHosted" in z and z.startswith("(event"):
        print(chr(10).join(x[:260] for x in L[i:i+30]))
