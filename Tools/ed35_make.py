import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurHaarLod")
alle = BT.find_nodes(g, "")
for k, i in zip(alle, BT.get_node_infos(alle)):
    t = str(i.type_id)
    if "MakeHairGroupDesc" in t:
        print("ED35-M", k.get_name(), t)
        for p in list(i.input_pins) + list(i.output_pins):
            print("ED35-M    ", p.name, "conn", len(list(p.connected_pins)), "wert", str(BT.get_pin_value(p.pin_id))[:40])
        break
