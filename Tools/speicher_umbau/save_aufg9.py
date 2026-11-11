import unreal
for p in ["/Game/Ash/Core/SurvivalGamemode","/Game/Ash/Core/Components/BPC_SharedActions","/Game/Ash/Core/Components/AC_AshCharakterClient"]:
    a = unreal.load_asset(p)
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
