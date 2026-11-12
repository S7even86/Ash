import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG="ED35-N"
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
for gn in ("FigurAnwenden","FigurLaden","OnRep_AshFigurCode"):
    g = BT.get_graph(b, gn)
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    print(TAG, gn, len(alle))
    for k,i in zip(alle, infos):
        t=str(getattr(i,"type_id",""))
        if gn=="FigurAnwenden" and not ("SetGroomAsset" in t or "SetBindingAsset" in t or "FigurHaarLod" in t): continue
        if gn!="FigurAnwenden" and not any(s in t for s in ("FigurStandard","FigurAnwenden","Branch","IfThenElse","Verbinden","IsLocally","Greater","Length")): continue
        print(TAG, k.get_name(), t)
        for p in list(i.input_pins)+list(i.output_pins):
            cp=[str(x) for x in p.connected_pins]
            print(TAG, "   ", p.name, "dir", "in" if p in list(i.input_pins) else "out", "conn", len(cp), cp[:3], str(BT.get_pin_value(p.pin_id))[:60] if not cp else "")
