import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED26: Play laeuft")
for nm, p in (("kl", "/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung"), ("cv", "/Game/Ash/Core/Others/BP_CharacterView")):
    b = unreal.load_asset(p)
    if not b:
        print("ED26 fehlt", p); continue
    out = []
    for n, g in bt_dsl.graphs(b).items():
        out.append(";;;; GRAPH " + n)
        out.append(str(BT.read_graph_dsl(g)))
    open("H:/ASH/Saved/qa/hm/ed26_%s.txt" % nm, "w", encoding="utf-8").write("\n".join(out))
    print("ED26 ok", nm, len(out))
