import unreal
o=""
for p in ["/Game/Ash/Core/Items/DT_ItemData"]:
    pass
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine","DataTable")):
    n=str(a.asset_name)
    if "Item" in n: o += "%s %s\n" % (n, a.package_name)
open(OUT,"w",encoding="utf-8").write(o)
