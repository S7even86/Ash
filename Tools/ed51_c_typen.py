import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_ChatSystem_PlayerControllerComponent"); g = bt_dsl.graphs(bp)["EventGraph"]
for t in ("SendMessage", "GetPlayerName", "AnzeigeName"):
    print("ED51T", t, [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, t)][:12])
