import unreal
p = "/Game/Ash/Core/Libraries/BFL_AshReise"
if not unreal.EditorAssetLibrary.does_asset_exist(p):
    f = unreal.BlueprintFunctionLibraryFactory()
    a = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BFL_AshReise", "/Game/Ash/Core/Libraries", None, f)
    print("PROBE angelegt", a, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
else:
    print("PROBE vorhanden")
