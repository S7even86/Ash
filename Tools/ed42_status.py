import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("ED42 play=", les.is_in_play_in_editor())
print("ED42 map=", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
print("ED42 dirtymaps=", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
