import unreal
TAG = "ED54-0B"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
print(TAG, "Laden:", les.load_level("/Game/Ash/World/Maps/L_AshTests"))
print(TAG, "Karte:", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
print(TAG, "dirty Karten:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
