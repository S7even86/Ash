import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
for n in ("FensterSchliessen", "FensterAnwenden"):
    g = bt_dsl.graphs(bp)[n]
    print(n, len(BT.find_nodes(g, "")), repr(str(BT.read_graph_dsl(g))[:300]))
print(open("G:/Game/Tools/_fs_alt.txt", encoding="utf-8").read()[:200])
