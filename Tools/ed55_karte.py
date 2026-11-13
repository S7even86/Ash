import unreal
cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
print("ED55-KARTE aktuell", cur, "dirty", dirty)
if not dirty and "L_AshTests" not in cur:
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
    print("ED55-KARTE L_AshTests geladen")
