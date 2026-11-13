import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance"); gs = bt_dsl.graphs(bp)
open("H:/ASH/Saved/qa/hm/ed54_lesen8.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(gs["EventGraph"]))); print("ED54-L8")
