import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
print("ED37-E methods", [m for m in dir(BT) if not m.startswith("_")])
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "EventGraph")
alle = BT.find_nodes(g, "")
for k, i in zip(alle, BT.get_node_infos(alle)):
    if k.get_class().get_name() != "K2Node_CustomEvent": continue
    for p in i.output_pins:
        print("ED37-E pin", p.name, [d for d in dir(p) if not d.startswith("_")])
        for a in ("pin_type","type","category","sub_category","container_type","is_array","value_type"):
            try: print("ED37-E  ", a, getattr(p,a))
            except Exception as e: pass
    print("ED37-E info", [d for d in dir(i) if not d.startswith("_")])
    try:
        print("ED37-E export", unreal.SystemLibrary.get_object_name(k))
    except Exception as e: print(e)
    for m in ("export_text","get_editor_property"):
        pass
