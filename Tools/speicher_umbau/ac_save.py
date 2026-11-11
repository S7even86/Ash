import unreal
ac = unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient")
print("PROBE ac saved", unreal.EditorAssetLibrary.save_loaded_asset(ac, only_if_is_dirty=False))
