import unreal
for p in ARGS:
    print(p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
