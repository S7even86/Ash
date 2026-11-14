import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
fl = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine","DataTable")], recursive_paths=True, package_paths=["/Game/Ash"])
for a in ar.get_assets(fl): print("DT", a.package_name, a.get_asset().get_editor_property("row_struct").get_name() if a.get_asset() else "")
