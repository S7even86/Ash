import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for p in ("/Game/Ash/Core/Libraries/BFL_OnlineSystem",):
    refs = ar.get_referencers(p, unreal.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True, include_searchable_names=True, include_soft_management_references=False, include_hard_management_references=False))
    print("ED51-REF", p, sorted(str(r) for r in refs))
