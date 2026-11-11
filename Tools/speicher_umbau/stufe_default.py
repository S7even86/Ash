import unreal
sd = unreal.load_asset("/Game/Ash/Core/Save/SAV_ServerData")
unreal.BlueprintEditorLibrary.compile_blueprint(sd)
cls = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C")
unreal.get_default_object(cls).set_editor_property("AshReiseStufe", 1)
print("PROBE stufe", unreal.get_default_object(cls).get_editor_property("AshReiseStufe"))
