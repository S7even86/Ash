import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED39-K: Play laeuft")
d = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if d:
    raise RuntimeError(f"ED39-K: Karte ungespeichert {d}")
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
print("ED39-K Karte", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
