import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
out = []
for n, g in bt_dsl.graphs(b).items():
    out.append(";;;; GRAPH " + n)
    out.append(str(BT.read_graph_dsl(g)))
open("H:/ASH/Saved/qa/hm/ed37_ac_nach.txt", "w", encoding="utf-8").write("\n".join(out))
print("ED37-D fertig, Play", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), "status", b.get_editor_property("status"))
