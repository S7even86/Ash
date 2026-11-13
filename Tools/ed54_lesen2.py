import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient"); out = []
for k, g in bt_dsl.graphs(bp).items():
    d = str(BT.read_graph_dsl(g))
    if "WerDarf" in d:
        out.append(f";;;; {k}\n{d}")
open("H:/ASH/Saved/qa/hm/ed54_lesen2.txt", "w", encoding="utf-8").write("\n".join(out)); print("ED54-L2", len(out))
