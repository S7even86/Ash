import unreal
for p in ["/Game/Ash/Core/Components/BPC_AshCharakterServer", "/Game/Ash/Core/Components/AC_AshCharakterClient", "/Game/Ash/Core/Save/SAV_ServerData", "/Game/Ash/Core/Components/BPC_ServerSaveSystem"]:
    a = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(a)
    print("PROBE saved", p, unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False))
