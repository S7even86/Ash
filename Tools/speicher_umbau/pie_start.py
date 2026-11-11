import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("PROBE level", w.get_name())
les.editor_request_begin_play()
print("PROBE requested")
