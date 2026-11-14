import unreal
o = ""
for p in ARGS:
    o += "%s %s\n" % (p, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False))
open(OUT, "w").write(o); print(o)
