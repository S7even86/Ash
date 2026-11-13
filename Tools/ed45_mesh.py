# ED45: nur lesen - Material-Slots, Bounds von Gesicht K1 und Koerper
import unreal
for p in ("/Game/Ash/Characters/MetaHumans/Koepfe/Unpacked/MH_Ash_M_K1/Face/SKM_MH_Ash_M_K1_FaceMesh","/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"):
    m = unreal.load_asset(p)
    print("ED45-MESH", p.split("/")[-1], "bounds", m.get_bounds().origin, m.get_bounds().box_extent)
    for i, mt in enumerate(m.get_editor_property("materials")):
        print("ED45-MESH  slot", i, mt.get_editor_property("material_slot_name"), mt.get_editor_property("material_interface").get_name() if mt.get_editor_property("material_interface") else None)
    try:
        print("ED45-MESH  lods", m.get_lod_num(), [ (i, unreal.SkeletalMeshEditorSubsystem().get_lod_build_settings(m,i).get_editor_property("recompute_normals") ) for i in range(0)])
    except Exception as e: print("lod", e)
