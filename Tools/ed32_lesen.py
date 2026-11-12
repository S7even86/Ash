# ed32: AC_AshFigur lesen - Graphen, Zeilen mit Groom (nichts aendern)
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
out = open("H:/ASH/Saved/qa/hm/ed32_figur.txt", "w", encoding="utf-8")
for n, g in bt_dsl.graphs(b).items():
    t = str(BT.read_graph_dsl(g))
    out.write("=== %s (%d)\n%s\n" % (n, len(t), t))
    print("ED32", n, len(t), "Groom" in t)
out.close()
