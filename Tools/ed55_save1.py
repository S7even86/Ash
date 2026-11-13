import unreal, sys
for p in sys.argv[1:]:
    print("ED55-SAVE", p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
