import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = BT.get_graph(bp, "Load Customization")
print("ED21", BT.read_graph_dsl(g))
rt = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Assets/Art/RenderTarget/RT_CharacterView")
print("ED21 RT", rt.get_editor_property("size_x"), rt.get_editor_property("size_y"))
