# ed32: Vergleichslauf - Aufruf FigurHaarLod am Ende von FigurAnwenden nur im Speicher entfernen (Pins loesen), zum Wiedereinhaengen ed32_fix1.py laufen lassen. Speichert nichts.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurAnwenden")
alle = BT.find_nodes(g, "")
n = 0
for k, i in zip(alle, BT.get_node_infos(alle)):
    if str(getattr(i, "type_id", "")).endswith("|FigurHaarLod"):
        BT.delete_node(k); n += 1
BT.compile_blueprint(b)
print("ED32 entfernt", n, "FigurHaarLod" in str(BT.read_graph_dsl(g)))
