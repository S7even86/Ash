import unreal, sys
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
print("ED20", [m for m in dir(BT) if "graph" in m.lower()])
print("ED20 graphs", BT.get_graphs(bp) if hasattr(BT,"get_graphs") else "?")
print(BT.read_graph_dsl(BT.get_graph(bp, "GroomLodFrei")))
