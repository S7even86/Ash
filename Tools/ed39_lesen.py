import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
open("H:/ASH/Saved/qa/hm/ed39_zufall_jetzt.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(bt_dsl.graphs(b)["FigurZufall"])))
