import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for p in ("/Game/Ash/UI/Menus/WBP_AshLager", "/Game/Ash/UI/Menus/WBP_AshCoop"):
    b = unreal.load_asset(p)
    print("ED32", p.split("/")[-1], list(bt_dsl.graphs(b)))
    for n, g in bt_dsl.graphs(b).items():
        t = str(BT.read_graph_dsl(g))
        if "CharacterPick" in t or "Aussehen" in t or "Appearance" in t:
            print("ED32   ", n, "->", [l.strip()[:200] for l in t.split(chr(10)) if "CharacterPick" in l or "Aussehen" in l][:4])
