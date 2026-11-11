import unreal
sd = unreal.load_asset("/Game/Ash/Core/Save/SAV_ServerData")
unreal.BlueprintEditorLibrary.compile_blueprint(sd)
c = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C"))
c.set_editor_property("AshWerDarf", 1)
print("PROBE AshWerDarf", c.get_editor_property("AshWerDarf"), "Stufe", c.get_editor_property("AshReiseStufe"), unreal.EditorAssetLibrary.save_loaded_asset(sd, False))
