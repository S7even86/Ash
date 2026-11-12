import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
for fn in ("FigurZufall", "AnzahlVon", "FigurAnwenden"):
    g = bt_dsl.graphs(b)[fn]
    for k in BT.find_nodes(g, ""):
        if "FunctionResult" in k.get_name() or "FunctionEntry" in k.get_name():
            i = BT.get_node_infos([k])[0]
            for p in list(i.input_pins) + list(i.output_pins):
                print("ED39-T2", fn, k.get_name(), str(p.name), {a: str(getattr(p, a)) for a in dir(p) if not a.startswith("_") and a in ("type", "pin_type", "category", "container_type", "sub_category", "sub_category_object", "direction")})
