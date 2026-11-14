import unreal
reg=unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in reg.get_assets_by_path("/Game/MetaHumans/MH_Ash_M/Body", recursive=True):
    if str(a.asset_class_path.asset_name)=="SkeletalMesh":
        m=a.get_asset(); o+=str(a.package_name)+"\n"
        for s in m.materials: o+="  %s -> %s\n"%(s.material_slot_name, s.material_interface.get_path_name() if s.material_interface else None)
open(OUT,"w",encoding="utf-8").write(o)
