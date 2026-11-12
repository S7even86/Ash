import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
rt = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Assets/Art/RenderTarget/RT_CharacterView")
print("ED20 rt", rt.get_editor_property("size_x"), rt.get_editor_property("size_y"), rt.get_editor_property("render_target_format"))
for g in ("Load Customization",):
    print("ED20 DSL", g)
    print(BT.read_graph_dsl(BT.get_graph(bp, g)))
