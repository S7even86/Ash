import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
out = []
for n, g in bt_dsl.graphs(b).items():
    out.append(";;;; GRAPH " + n)
    out.append(str(BT.read_graph_dsl(g)))
open("H:/ASH/Saved/qa/hm/ed35_vor.txt", "w", encoding="utf-8").write("\n".join(out))
print("ED35-VOR dirty:", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if "AshFigur" in str(x)], "alle dirty:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
