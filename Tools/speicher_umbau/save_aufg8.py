import unreal
for p in ["/Game/Ash/Core/Save/SAV_ServerData","/Game/Ash/Core/Components/AC_AshCharakterClient","/Game/Ash/Core/Components/BPC_AshCharakterServer","/Game/Ash/UI/Menus/WBP_AshPauseMenu"]:
    a = unreal.load_asset(p)
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
