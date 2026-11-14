import unreal
assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cdo = unreal.get_default_object(unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.BFL_AshMenuDaten_C"))
unreal.SystemLibrary.execute_console_command(w, "culture=de")
try:
    for k, a in (("hm.ch.level_played", ("1", "1 min")), ("hm.ch.last", ("Welt", "1 min"))):
        r = str(cdo.call_method("Fmt", (k, a[0], a[1], "", "", w)))
        print("DE", k, repr(r), [hex(ord(c)) for c in r if ord(c) > 126 or c == " "][:12])
finally:
    unreal.SystemLibrary.execute_console_command(w, "culture=en")
