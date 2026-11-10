# U5 u3.9 (10.11. nachts, Überwacher: K1-Schädel gegen altes Ash): vergleicht SKM_MH_Ash_M_K1_FaceMesh mit SKM_MH_Ash_M_FaceMesh (Kopie des alten Projekts,
# DNA-Hash gleich dem alten Ash). Ergebnis 10.11. 06:05: Grenzen, Scheitelzahl (19285) und 11 Knochenlagen identisch (Abw. 0,0 cm).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_09_schaedel.py" --project Ash --timeout 120
import unreal
TAG = "ASH-U3-SCHAEDEL"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
P = {"K1": "/Game/Ash/Characters/MetaHumans/Koepfe/Unpacked/MH_Ash_M_K1/Face/SKM_MH_Ash_M_K1_FaceMesh",
     "Alt": "/Game/MetaHumans/MH_Ash_M/Face/SKM_MH_Ash_M_FaceMesh"}
KNOCHEN = ["head", "FACIAL_C_FacialRoot", "FACIAL_C_Forehead", "FACIAL_C_Skull", "FACIAL_L_Eye", "FACIAL_R_Eye", "FACIAL_C_Nose", "FACIAL_C_Chin", "FACIAL_L_Cheek", "FACIAL_R_Cheek", "FACIAL_C_Jaw", "FACIAL_L_Ear", "FACIAL_R_Ear"]
erg = {}
akt = []
for k, pfad in P.items():
    m = unreal.load_asset(pfad)
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 100000), unreal.Rotator(0, 0, 0))
    akt.append(a)
    c = a.skeletal_mesh_component
    c.set_skeletal_mesh_asset(m)
    b = m.get_imported_bounds()
    lods = m.get_editor_property("lod_info") if False else None
    try:
        nv = unreal.EditorSkeletalMeshLibrary.get_num_verts(m, 0)
    except Exception:
        nv = None
    pos = {}
    for kn in KNOCHEN:
        if c.does_socket_exist(kn):
            v = c.get_socket_location(kn) - a.get_actor_location()
            pos[kn] = (round(v.x, 2), round(v.y, 2), round(v.z, 2))
    erg[k] = {"box": (round(b.box_extent.x, 2), round(b.box_extent.y, 2), round(b.box_extent.z, 2)), "origin_z": round(b.origin.z, 2), "verts_lod0": nv, "lods": m.get_num_lods() if hasattr(m, "get_num_lods") else None, "pos": pos}
    print(TAG, k, erg[k]["box"], erg[k]["origin_z"], "verts", nv, "lods", erg[k]["lods"])
for kn in KNOCHEN:
    a, b = erg["K1"]["pos"].get(kn), erg["Alt"]["pos"].get(kn)
    if a and b:
        d = max(abs(a[i] - b[i]) for i in range(3))
        print(TAG, f"{kn}: K1 {a} Alt {b} Abw. {round(d, 2)} cm")
for a in akt:
    eas.destroy_actor(a)
print(TAG, "PASSED Vergleich fertig, Hilfs-Akteure entfernt")
