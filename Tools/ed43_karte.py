import unreal
d=[str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
print("ED43 dirty maps",d)
if not d and not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
print("ED43 karte",unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
