import unreal
for p in ["/Game/Ash/Core/Libraries/BFL_AshReise","/Game/Ash/Core/Components/BPC_AshCharakterServer"]:
    print("PROBE save", p, unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(p), False))
