import unreal
o=""
for p in ARGS:
    mi=unreal.load_asset(p)
    mat=mi.get_base_material() if hasattr(mi,"get_base_material") else mi
    o+="%s base=%s\n"%(p,mat.get_path_name() if mat else None)
    try:
        ml=unreal.MaterialEditingLibrary
        o+=" vec: %s\n"%[str(n) for n in ml.get_vector_parameter_names(mat)]
        o+=" sca: %s\n"%[str(n) for n in ml.get_scalar_parameter_names(mat)]
        o+=" tex: %s\n"%[str(n) for n in ml.get_texture_parameter_names(mat)]
        o+=" sw: %s\n"%[str(n) for n in ml.get_static_switch_parameter_names(mat)]
    except Exception as e: o+=" ERR %s\n"%e
    for g in ("two_sided","blend_mode","shading_model"):
        try: o+=" %s=%s\n"%(g,mat.get_editor_property(g))
        except Exception as e: pass
    for u in ("used_with_skeletal_mesh","used_with_morph_targets","used_with_nanite"):
        try: o+=" %s=%s\n"%(u,mat.get_editor_property(u))
        except Exception as e: o+=" %s ERR\n"%u
open(OUT,"w",encoding="utf-8").write(o)
