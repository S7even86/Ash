import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
for gn in ("FigurLaden", "FigurSpeichern"):
    g = BT.get_graph(b, gn)
    alle = BT.find_nodes(g, "")
    for k, i in zip(alle, BT.get_node_infos(alle)):
        t = str(i.type_id)
        if not any(s in t for s in ("Branch", "IfThenElse", "FigurAnwenden", "FigurStandard", "AussehenSichern", "SaveGameToSlot", "FigurHaarLod", "Entry")) and "Entry" not in k.get_name(): continue
        outs = [(str(p.name), len(list(p.connected_pins))) for p in i.output_pins if p.type_id == "Exec"]
        ins = [(str(p.name), len(list(p.connected_pins))) for p in i.input_pins if p.type_id == "Exec"]
        print("ED37-L", gn, k.get_name(), t[:70], "in", ins, "out", outs)
