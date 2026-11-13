import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED47: Play laeuft")
print("ED47 gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_SPFP_Manny_FirstPerson")))
