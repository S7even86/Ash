import unreal
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(): print("DIRTY", p.get_name())
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(): print("DIRTYMAP", p.get_name())
