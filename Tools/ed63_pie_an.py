import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError("Play laeuft")
print("Karte:", unreal.EditorLevelLibrary.get_editor_world().get_name())
les.editor_request_begin_play()
