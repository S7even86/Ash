import unreal
for p in ARGS:
    a = unreal.load_asset(p); print("save", p, unreal.EditorAssetLibrary.save_loaded_asset(a, False))
