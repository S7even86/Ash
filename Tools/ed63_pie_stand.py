import unreal
print("PIE laeuft:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
