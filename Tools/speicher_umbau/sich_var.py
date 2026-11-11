import unreal
sd = unreal.load_asset("/Game/Ash/Core/Save/SAV_ServerData")
unreal.BlueprintEditorLibrary.compile_blueprint(sd)
cls = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C")
d = unreal.get_default_object(cls)
for n in ("AshSicherungen", "AshSicherungNext", "AshSicherungNZ", "AshUidZuChar"):
    v = d.get_editor_property(n)
    print("PROBE", n, type(v).__name__, v)
print("PROBE save", unreal.EditorAssetLibrary.save_loaded_asset(sd, False))
