import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
print("ED42",str(BT.read_graph_dsl(bt_dsl.graphs(bp)["FigurKopfOwner"])).replace(chr(10)," | ")[:3000])
