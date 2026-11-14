import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cdo = unreal.get_default_object(unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.BFL_AshMenuDaten_C"))
r = str(cdo.call_method("Fmt", ("hm.ch.level_played", "1", "1 min", "", "", w)))
print("R", repr(r), [hex(ord(c)) for c in r])
unreal.SystemLibrary.execute_console_command(w, "culture=en")
