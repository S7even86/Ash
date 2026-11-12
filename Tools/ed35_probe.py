import unreal
TAG="ED35-PROBE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print(TAG, "play", les.is_in_play_in_editor())
print(TAG, [p for p in dir(unreal.HairGroupDesc) if not p.startswith("_")][:60])
d = unreal.HairGroupDesc()
for p in dir(d):
    if p.startswith("_") or callable(getattr(d,p)): continue
    print(TAG, "default", p, getattr(d,p))
ar = unreal.AssetRegistryHelpers.get_asset_registry()
fl = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/HairStrandsCore","GroomAsset")], package_paths=["/Game/Ash/Characters"], recursive_paths=True)
for a in ar.get_assets(fl):
    o = a.get_asset()
    try:
        n = len(o.get_editor_property("hair_groups_info"))
    except Exception as e:
        n = "?%s"%e
    print(TAG, "groom", str(a.package_name), n)
