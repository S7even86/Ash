import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert not les.is_in_play_in_editor()
P = "/Game/Ash/Characters/Player/Figur/AC_AshFigur"
b = unreal.load_asset(P)
unreal.BlueprintEditorLibrary.compile_blueprint(b)
print("ED28 status", b.get_editor_property("status"))
print("ED28 save", unreal.EditorAssetLibrary.save_asset(P, False))
print("ED28 dirty", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
print("ED28 clients", unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings").get_editor_property("PlayNumberOfClients"))
