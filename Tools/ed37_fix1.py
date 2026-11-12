import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED37-F1"
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurAnServer")
r = BT.find_node_types(g, "SERVERFigurCode")
for x in r: print(TAG, "typ", str(x)[:300])
for gn in ("FigurLaden",):
    gg = BT.get_graph(b, gn)
    for k in BT.find_nodes(gg, ""):
        if "DynamicCast" in k.get_name():
            i = BT.get_node_infos([k])[0]
            print(TAG, k.get_name(), i.type_id)
