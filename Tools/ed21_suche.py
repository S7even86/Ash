import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = BT.get_graph(bp, "Load Customization")
for q in ("ResizeRenderTarget", "TextureTarget"):
    r = BT.find_node_types(g, q)
    print("ED21", q, [str(getattr(x,'type_id',x)) for x in r][:10])
