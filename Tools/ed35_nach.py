import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
BT.compile_blueprint(b)
print("ED35-NACH status", b.get_editor_property("status"), "Fehler", bt_dsl.compile_errors(b.get_name())[1])
out = []
for n, g in bt_dsl.graphs(b).items():
    out.append(";;;; GRAPH " + n); out.append(str(BT.read_graph_dsl(g)))
open("H:/ASH/Saved/qa/hm/ed35_nach.txt", "w", encoding="utf-8").write("\n".join(out))
