import unreal
pm=unreal.load_object(None,"/InterchangeAssets/Materials/PBRSurfaceMaterial_MR.PBRSurfaceMaterial_MR")
o=""
for p in ["used_with_skeletal_mesh","two_sided","shading_model","blend_mode","used_with_morph_targets","used_with_nanite"]:
    try: o+="%s=%s\n"%(p,pm.get_editor_property(p))
    except Exception as e: o+="%s err\n"%p
mi=unreal.load_asset("/Game/Vendor/CGTrader/medieval_clothes/Material")
o+="mi two_sided override %s\n"%mi.get_editor_property("base_property_overrides")
# Vergleich: Wool pants MI parent
w=unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/MI_AshWool_Pants")
o+="wool parent %s\n"%w.get_editor_property("parent").get_path_name()
for n in ["SK_AshLinen_Pants_MH","SK_AshLinen_Shirt_MH","SK_AshLinen_Shoes_MH","SK_AshWool_Pants_MH"]:
    m=unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/"+n)
    o+="%s verts? skel=%s\n"%(n,m.get_editor_property("skeleton").get_path_name() if m.get_editor_property("skeleton") else None)
open(OUT,"w",encoding="utf-8").write(o)
