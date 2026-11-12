import unreal
print("ED38-DIRTY play=", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("ED38-DIRTY", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
