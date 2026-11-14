import unreal
for p in ARGS:
    a = unreal.load_asset(p)
    print(p, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
print("dirty danach:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()][:40])
