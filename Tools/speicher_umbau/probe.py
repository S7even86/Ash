import unreal, os
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
print("PROBE play_world:", "ja" if gw else "nein")
print("PROBE lock:", os.path.exists(r"H:\ASH\Saved\ash_pie.lock"))
print("PROBE level:", unreal.EditorLevelLibrary.get_editor_world().get_name() if False else ues.get_level_viewport_camera_info() is not None)
