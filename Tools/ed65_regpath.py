import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in ar.get_all_assets():
    n=str(a.asset_name)
    if any(x in n for x in ARGS): o += "%s\n" % a.package_name
open(OUT,"w",encoding="utf-8").write(o)
