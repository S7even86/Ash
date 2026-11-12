import sys, unreal
ziel = sys.argv[1]
d = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if d: raise RuntimeError(f"ED23 Karte ungespeichert {d}")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("ED23 Play laeuft")
cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if ziel not in cur: unreal.EditorLoadingAndSavingUtils.load_map(ziel)
print("ED23 Karte", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
