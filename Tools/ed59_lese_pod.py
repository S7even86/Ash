import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
open("H:/ASH/Saved/qa/ui59/fensterpod.dsl", "w", encoding="utf-8").write(str(BT.read_graph_dsl(bt_dsl.graphs(bp)["FensterPod"])))
open("H:/ASH/Saved/qa/ui59/fensterpod_vorher_gesicht.dsl", "w", encoding="utf-8").write(str(BT.read_graph_dsl(bt_dsl.graphs(bp)["FensterGesicht"])))
