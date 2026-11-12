import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for f in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/HairStrandsCore", "GroomAsset")):
    n = str(f.asset_name)
    if "Eyelash" in n:
        a = f.get_asset()
        print("ED32", n, f.package_name)
        for gi, g in enumerate(a.get_editor_property("hair_groups_lod")):
            t = g.get_editor_property("lo_ds")
            print("ED32  gruppe", gi, len(t), [(str(l.get_editor_property("geometry_type")).split(".")[-1].split(":")[0], round(l.get_editor_property("screen_size"), 3)) for l in t])
