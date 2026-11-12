import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
for n, g in bt_dsl.graphs(b).items():
    if n.startswith("Groom"):
        print("ED32 ===", n); print(str(BT.read_graph_dsl(g)))
