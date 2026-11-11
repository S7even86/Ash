import unreal
a = unreal.load_asset("/Game/Ash/Core/Save/SAV_ServerData")
print("PROBE sd saved", unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False))
