import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in ar.get_all_assets():
    n=str(a.asset_name)
    if "InventorySystem" in n or n.startswith("BFL_Inv"): o += "%s %s\n" % (a.package_name, a.asset_class_path.asset_name)
open(OUT,"w",encoding="utf-8").write(o)
