import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
gc = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class()
pb = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance")
print("ED40 Eltern", pb)
g = bt_dsl.graphs(pb)
print("ED40 graphen", list(g.keys()))
out = []
for n, gr in g.items():
    t = str(BT.read_graph_dsl(gr))
    if "oading" in t or n == "AddLoadingScreen":
        out.append(f"=== {n}\n" + t)
open("H:/ASH/Saved/qa/hm/ed40_gi_eltern.txt", "w", encoding="utf-8").write("\n".join(out))
