import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED37-S: Play laeuft")
p = "/Game/Ash/Characters/Player/Figur/AC_AshFigur"
b = unreal.load_asset(p)
print("ED37-S gespeichert:", unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False))
print("ED37-S dirty danach", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
