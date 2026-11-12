import sys, unreal
MAP = "/Game/Ash/World/Maps/L_AshTests"
cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
print("ED25 Karte", cur, "dirty", dirty)
if len(sys.argv) > 1 and sys.argv[1] == "laden":
    if dirty:
        raise RuntimeError("ED25: Karte ungespeichert, kein Laden")
    if cur != MAP:
        unreal.EditorLoadingAndSavingUtils.load_map(MAP)
        print("ED25 geladen", MAP)
