import unreal
print("dirty maps", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("load", les.load_level("/Game/Ash/World/Maps/L_AshTests"))
print("MAP", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
