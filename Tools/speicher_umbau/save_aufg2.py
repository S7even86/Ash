import unreal
for p in ["/Game/Ash/Core/Save/SAV_AshCharacter","/Game/Ash/Core/Components/AC_AshCharakterClient"]:
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(p), False))
