import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ps = unreal.load_object(None, "/Script/UnrealEd.Default__LevelEditorPlaySettings")
print("ED35-P4 play", les.is_in_play_in_editor(), "clients", ps.get_editor_property("PlayNumberOfClients"))
print("ED35-P4", [m for m in dir(unreal.GameplayStatics) if "spawn" in m.lower()])
print("ED35-P4", [m for m in dir(unreal.EditorLevelLibrary) if "spawn" in m.lower() or "pie" in m.lower()])
