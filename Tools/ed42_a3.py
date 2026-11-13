import unreal
imc=unreal.load_asset("/Game/Ash/Core/Input/Player/IMC_Default")
for m in imc.get_editor_property("default_key_mappings").get_editor_property("mappings"):
    a=m.get_editor_property("action")
    if a and "ChangeView" in a.get_name(): print("ED42 map",a.get_name(),m.get_editor_property("key").get_editor_property("key_name"))
