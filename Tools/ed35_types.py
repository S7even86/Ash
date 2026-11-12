import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurHaarLod")
for q in ("HairGroupDesc", "Members", "SetFields"):
    try:
        r = BT.find_node_types(g, q) if True else None
        print("ED35-TY", q, [str(x) for x in list(r)[:20]])
    except Exception as e:
        print("ED35-TY", q, "err", str(e)[:200])
