import unreal
gi = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance")
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
print("PROBE schalter", cdo.get_editor_property("AshCharakterDateiAn"))
print("PROBE gi saved", unreal.EditorAssetLibrary.save_loaded_asset(gi, only_if_is_dirty=False))
