import unreal
for p in ["/Game/Ash/Core/Components/BPC_PlayerComponent","/Game/Ash/Core/Components/BPC_PlayerInventoryComponent","/Game/Ash/Core/Components/BPC_AshCharakterServer"]:
    a = unreal.load_asset(p)
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
