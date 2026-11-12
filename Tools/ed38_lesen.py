import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
gs = bt_dsl.graphs(b)
print("ED38-LESEN dirty", unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
for n in ("FigurHaarLod", "FigurLaden", "FigurAugenBegrenzen"):
    open(f"H:/ASH/Saved/qa/hm/ed38_ac_{n}.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(gs[n])))
print("ED38-LESEN", list(gs))
