import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
out=[]
for p in ["/Game/Vendor/Cultist/CharacterParts_Cultist/Materials/MI_cultist_pants_01"]:
    out.append("REF-BY "+p)
    for r in ar.get_referencers(p, unreal.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)): out.append("  "+str(r))
for p in ["/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH","/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie"]:
    out.append("DEPS "+p)
    for r in ar.get_dependencies(p, unreal.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)): out.append("  "+str(r))
for p in ["/Game/Vendor/Cultist/CharacterParts_Cultist/Textures/Pants_Shoes/T_pants_light_02_D_2"]:
    out.append("EXISTS %s %s" % (p, unreal.EditorAssetLibrary.does_asset_exist(p)))
open(OUT,"w").write("\n".join(out)); print("ok")
