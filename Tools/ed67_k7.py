import unreal
base="/Game/Vendor/CGTrader/medieval_clothes/"
m=unreal.load_asset(base+"Material")
o=""
for s in m.get_editor_property("scalar_parameter_values"): o+="scalar %s %s\n"%(s.parameter_info.name,s.parameter_value)
sp=m.get_editor_property("static_parameters") if False else None
try:
    st=m.get_static_parameters() if hasattr(m,'get_static_parameters') else None
    o+="static %s\n"%st
except Exception as e: o+="st err %s\n"%e
for n in ["16_DefaultMaterial_BaseColor"]:
    t=unreal.load_asset(base+n)
    o+="%s %sx%s srgb=%s comp=%s\n"%(n,t.blueprint_get_size_x(),t.blueprint_get_size_y(),t.get_editor_property("srgb"),t.get_editor_property("compression_settings"))
    unreal.AssetToolsHelpers.get_asset_tools()
pm=unreal.load_object(None,"/InterchangeAssets/Materials/PBRSurfaceMaterial_MR.PBRSurfaceMaterial_MR")
o+="parent %s\n"%pm
try:
    o+="parent used textures %s\n"%[t.get_path_name() for t in unreal.MaterialEditingLibrary.get_used_textures(pm)]
except Exception as e: o+="e %s\n"%e
open(OUT,"w",encoding="utf-8").write(o)
