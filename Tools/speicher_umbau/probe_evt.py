import unreal
bp = unreal.load_asset("/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbe")
for g in bp.get_editor_property("ubergraph_pages"):
    for n in g.nodes:
        if isinstance(n, unreal.K2Node_CustomEvent):
            print("PROBE node", n.get_name(), n.get_editor_property("custom_function_name"))
            try:
                up = n.get_editor_property("user_defined_pins")
                print("PROBE udp", type(up), len(up))
            except Exception as e:
                print("PROBE udp err", str(e)[:200])
