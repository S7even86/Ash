import unreal
c = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
print("PROBE Schalter", c.get_editor_property("AshCharakterDateiAn"))
print("PROBE Stufe", unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C")).get_editor_property("AshReiseStufe"))
