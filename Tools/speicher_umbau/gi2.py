import unreal
for p in ["/Game/Ash/Core/BP_AshGameInstance", "/Game/Ash/Core/Components/BPC_AshCharakterServer"]:
    a = unreal.load_asset(p)
    print("PROBE saved", p, unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False))
