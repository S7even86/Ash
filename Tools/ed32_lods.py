import unreal
P = "/Game/Ash/Characters/MetaHumans/Grooms/K1/"
for n in ("Hair_S_BrushCut_K1", "Beard_S_Curly_K1", "Eyebrows_M_FlatThick_K1", "Eyelashes_S_Sparse"):
    a = unreal.load_asset(P + n) or unreal.load_asset("/Game/Ash/Characters/MetaHumans/Grooms/" + n)
    if not a:
        print("ED32", n, "nicht gefunden"); continue
    for gi, g in enumerate(a.get_editor_property("hair_groups_lod")):
        t = g.get_editor_property("lo_ds")
        print("ED32", n, a.get_path_name(), "gruppe", gi, "lods", len(t), [(str(l.get_editor_property("geometry_type")).split(".")[-1], round(l.get_editor_property("screen_size"), 3)) if hasattr(l, "get_editor_property") else "?" for l in t])
