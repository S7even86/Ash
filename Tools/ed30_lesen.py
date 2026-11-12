# ed30: AC_AshKleidung KleidungMasken/KleidungVerbinden lesen (nur lesen)
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung")
out = []
for n, g in bt_dsl.graphs(b).items():
    out.append(";;;; GRAPH " + n)
    out.append(str(BT.read_graph_dsl(g)))
open("H:/ASH/Saved/qa/hm/ed30_ackleidung.txt", "w", encoding="utf-8").write("\n".join(out))
print("ED30", len(out))
