import unreal
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
print("ED41-SAVE dirty vorher", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
print("ED41-SAVE", unreal.EditorAssetLibrary.save_loaded_asset(b, False))
print("ED41-SAVE dirty nachher", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
