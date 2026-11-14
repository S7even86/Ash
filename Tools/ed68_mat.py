import unreal
m=unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/SK_AshLinen_Pants_MH") 
o=""
if m is None:
    r=unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_class("SkeletalMesh")
    for a in r:
        if "AshLinen_Pants_MH" in str(a.asset_name): m=a.get_asset(); o+=str(a.package_name)+"\n"
for s in m.materials:
    mi=s.material_interface; o+="slot %s -> %s\n"%(s.material_slot_name, mi.get_path_name())
    mm=mi.get_base_material() if hasattr(mi,"get_base_material") else mi
    o+=" base %s\n"%mm.get_path_name()
    for p in ["shading_model","blend_mode","two_sided"]:
        try: o+="  %s=%s\n"%(p,mm.get_editor_property(p))
        except Exception as e: o+="  %s ERR\n"%p
    try:
        mp=mm.get_editor_property("shading_models"); o+="  shading_models=%s\n"%mp
    except: pass
    try:
        for pn in unreal.MaterialEditingLibrary.get_vector_parameter_names(mm): o+="  vec %s=%s\n"%(pn, unreal.MaterialEditingLibrary.get_material_default_vector_parameter_value(mm,pn))
        for pn in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mm): o+="  sc %s=%s\n"%(pn, unreal.MaterialEditingLibrary.get_material_default_scalar_parameter_value(mm,pn))
    except Exception as e: o+=" par ERR %s\n"%e
open(OUT,"w",encoding="utf-8").write(o)
