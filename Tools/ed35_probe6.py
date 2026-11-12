import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
fl = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/HairStrandsCore","GroomAsset")], package_paths=["/Game/Ash/Characters"], recursive_paths=True)
seen = {}
for a in ar.get_assets(fl):
    n = str(a.package_name).split("/")[-1]
    if "_K2" in n or "_K3" in n or "_K4" in n: continue
    o = a.get_asset()
    gr = o.get_editor_property("hair_groups_rendering")
    out = []
    for g in gr:
        gs = g.get_editor_property("geometry_settings")
        out.append(f"w={gs.get_editor_property('hair_width'):.3f} r={gs.get_editor_property('hair_root_scale'):.2f} t={gs.get_editor_property('hair_tip_scale'):.2f}")
    print("ED35-P6", n, "|", " ; ".join(out))
print("ED35-P6", [m for m in dir(unreal.GroomAsset) if "group" in m])
