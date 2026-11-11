import unreal
a = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshCharakterServer")
print("PROBE bpc saved", unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False))
