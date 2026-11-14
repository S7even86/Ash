import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("map", w.get_path_name(), "play", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("dirty maps", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty content", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()][:20])
