import json, unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError("Play laeuft schon")
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 2}}))
open(OUT, "w").write("StartPIE: %s\nmap %s\n" % (str(r.error) or "ok", unreal.EditorLevelLibrary.get_editor_world().get_name()))
