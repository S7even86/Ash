import unreal
for n in ("Beard_S_Curly_K1","Hair_S_BrushCut_K1","Eyebrows_M_FlatThick_K1"):
    a = unreal.load_asset(f"/Game/Ash/Characters/MetaHumans/Grooms/K1/{n}")
    try:
        g = a.get_editor_property("hair_groups_lod")
    except Exception as e:
        print("ED35-P5", n, "err", e); continue
    for gi, grp in enumerate(g):
        lods = grp.get_editor_property("lods")
        for li, l in enumerate(lods):
            print("ED35-P5", n, "grp", gi, "lod", li, "screen", round(l.get_editor_property("screen_size"),3), "curve_dec", round(l.get_editor_property("curve_decimation"),2), "vert_dec", round(l.get_editor_property("vertex_decimation"),2), "thick", round(l.get_editor_property("thickness_scale"),2), "geom", l.get_editor_property("geometry_type"))
    print("ED35-P5", n, "rendering", [ (r.get_editor_property("lod_scale") if hasattr(r,'get_editor_property') else '') for r in []])
