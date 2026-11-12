import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = BT.get_graph(b, "EventGraph")
alle = BT.find_nodes(g, "")
for k, i in zip(alle, BT.get_node_infos(alle)):
    if k.get_class().get_name() != "K2Node_CustomEvent": continue
    print("ED37-E", k.get_name(), str(k.get_node_title()))
    for p in list(i.input_pins)+list(i.output_pins):
        print("ED37-E   pin", p.name, str(getattr(p,"pin_type",""))[:200], str(getattr(p,"type_name",""))[:100])
    for prop in ("function_flags","net_mode","reliable","b_net_reliable","custom_function_name","user_defined_pins"):
        try: print("ED37-E  ", prop, k.get_editor_property(prop))
        except Exception as e: print("ED37-E  ", prop, "ERR", str(e)[:80])
    print("ED37-E dir", [d for d in dir(k) if "flag" in d.lower() or "net" in d.lower() or "reli" in d.lower()])
