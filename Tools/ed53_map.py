import unreal
print("MAP", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name(), [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
