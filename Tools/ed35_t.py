import unreal
print("ED35-T", [m for m in dir(unreal.BlueprintEditorLibrary) if not m.startswith("_")])
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "FigurHaarLod")
k = [k for k in BT.find_nodes(g, "") if "MakeStruct" in k.get_name()][0]
print("ED35-T show", [(str(x.get_editor_property('property_name')), x.get_editor_property('show_pin')) for x in k.get_editor_property("show_pin_for_properties")])
print("ED35-T node methods", [m for m in dir(k) if not m.startswith("_") and ("node" in m or "pin" in m or "refresh" in m or "alloc" in m)])
