import unreal
print("ED51 dirty:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], "play:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
