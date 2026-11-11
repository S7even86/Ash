import unreal
for p in ["/Game/Ash/Core/Components/BPC_AshCharakterServer", "/Game/Ash/Core/Components/AC_AshCharakterClient", "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent", "/Game/Ash/Core/Components/BPC_PlayerComponent"]:
    a = unreal.load_asset(p)
    print("PROBE saved", p, unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False))
