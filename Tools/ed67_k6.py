import unreal
o=""
base="/Game/Vendor/CGTrader/medieval_clothes/"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path(base, recursive=True):
    o+="%s %s\n"%(a.asset_name,a.asset_class_path.asset_name)
m=unreal.load_asset(base+"Material")
o+=str(m)+"\n"
if isinstance(m, unreal.MaterialInstanceConstant):
    o+="parent %s\n"%m.get_editor_property("parent")
    for t in m.get_editor_property("texture_parameter_values"): o+="tex %s %s\n"%(t.parameter_info.name,t.parameter_value)
    for v in m.get_editor_property("vector_parameter_values"): o+="vec %s %s\n"%(v.parameter_info.name,v.parameter_value.export_text() if hasattr(v.parameter_value,'export_text') else v.parameter_value)
else:
    o+="domain %s\n"%m.get_editor_property("shading_model") if False else ""
    for e in unreal.MaterialEditingLibrary.get_used_textures(m) if hasattr(unreal.MaterialEditingLibrary,'get_used_textures') else []:
        o+="used tex %s\n"%e
    try: o+="usedtex %s\n"%[t.get_path_name() for t in unreal.MaterialEditingLibrary.get_used_textures(m)]
    except Exception as e: o+="err %s\n"%e
open(OUT,"w",encoding="utf-8").write(o)
