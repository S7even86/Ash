import unreal
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("ED38-DIRTY play=", les.is_in_play_in_editor())
print("ED38-DIRTY", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("ED38-DIRTY Schalter AshCharakterDateiAn=", unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class()).get_editor_property("AshCharakterDateiAn"))
print("ED38-DIRTY Karte", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
