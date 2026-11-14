import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
cv=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
gs=bt_dsl.graphs(cv)
open(OUT,"w",encoding="utf-8").write(str(BT.read_graph_dsl(gs["Load Customization"])))
