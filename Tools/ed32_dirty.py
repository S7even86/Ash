import unreal
print("ED32 dirty", [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
