import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurAnServer")
for k in BT.find_nodes(g, ""):
    if "CallFunction_4" in k.get_name():
        i = BT.get_node_infos([k])[0]
        for p in i.input_pins: print("ED37-T", str(p.name), p.type_id)
