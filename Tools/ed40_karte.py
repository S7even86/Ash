import sys, unreal
ziel = sys.argv[1] if len(sys.argv) > 1 else ""
if ziel:
    d = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"ED40K Karte ungespeichert {d}, kein Laden")
    print("ED40K laden", ziel, unreal.EditorLoadingAndSavingUtils.load_map(ziel) is not None)
print("ED40K aktuelle Karte", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
