import unreal
o=""
for p in ARGS:
    t=unreal.load_asset(p)
    for k in ("virtual_texture_streaming","never_stream","lod_group","mip_gen_settings","srgb","compression_settings","lod_bias","streamable"):
        try: o+="%s %s=%s\n"%(p.split("/")[-1],k,t.get_editor_property(k))
        except Exception as e: pass
open(OUT,"w").write(o)
