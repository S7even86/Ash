import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("AKTUELL", w.get_path_name())
print("DIRTYMAP", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
M = "/Game/Ash/World/Maps/L_AshTests"
if w.get_path_name().split(".")[0] != M:
    unreal.EditorLoadingAndSavingUtils.load_map(M)
print("JETZT", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
