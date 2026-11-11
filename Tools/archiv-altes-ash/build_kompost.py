# Komposter in Ash zusammensetzen (Kapitel 16, S7even 29.10.: Stationen bekommen eigene Modelle, „Ja, Komposter“).
# Lattenkasten 118 × 98 cm, 85 cm hoch: vier Eckpfosten und je Seite vier Bretter mit Lücken (Megascans WornWoodenBeamA wie Steinmetzbank
# und Vorrat). Zwei Modelle (S7even 30.10.: „voll soll er gefüllt sein und leer nix drin“): SM_AshCompost_Leer = nur der Kasten,
# SM_AshCompost_001 = Kasten mit Komposthaufen (Tools/blender/make_kompost.py, Ash-Beeterde MI_AshCropPlot_Soil);
# Megascans-Mist (Sichtung Nr. 182) bringt eine graue Bodenplatte mit und fiel deshalb weg. Kein Beiwerk am Boden. Beide am Weltursprung verschmolzen (Pivot unten Mitte), Nanite an, Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_kompost.py" --timeout 600
import unreal

TAG = "ASH-KOMPOST"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/Items/Compost"
M = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/"
BA = M + "WornWoodenBeamA/SM_WornWoodenBeamA_0"
ERDE = "/Game/Ash/Items/Farming/CropPlot/MI_AshCropPlot_Soil"
VX = 0.0
teile = []

t = unreal.AssetImportTask()
for k, v in (("filename", "G:/Game/Tools/blender/out/SM_AshCompost_Haufen.fbx"), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
haufen = unreal.load_asset(f"{DEST}/SM_AshCompost_Haufen")
if not haufen:
    raise RuntimeError(f"{TAG}: Haufen nicht importiert")
mats = list(haufen.static_materials)
for sl in mats:
    sl.material_interface = unreal.load_asset(ERDE)
haufen.set_editor_property("static_materials", mats)
eal.save_loaded_asset(haufen, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                              # vom FBX mitgebrachtes Leer-Material
    if a.split(".")[0].split("/")[-1] == "M_Erde":
        eal.delete_asset(a.split(".")[0])


def setz(pfad, mitte_unten, masse=None, rot=(0, 0, 0), s=None, hoehe=None, oben=None):
    """Teil so setzen, dass die Mitte der Unterseite seiner Hülle bei mitte_unten liegt (oben = Oberkante statt Unterseite).
    masse = Zielmaße (x, y, z) in Weltrichtung, s = gleichmäßige Skalierung, hoehe = gleichmäßig auf diese Höhe skalieren."""
    m = unreal.load_asset(pfad)
    if hoehe:
        b = m.get_bounding_box()
        s = hoehe / (b.max.z - b.min.z)
    a = eas.spawn_actor_from_object(m, unreal.Vector(0, 0, 0), unreal.Rotator(*rot))
    teile.append(a)
    if s:
        a.set_actor_scale3d(unreal.Vector(s, s, s))
    if masse:
        _, e = a.get_actor_bounds(False)
        sc = a.get_actor_scale3d()
        f = []
        for w in (a.get_actor_forward_vector(), a.get_actor_right_vector(), a.get_actor_up_vector()):   # lokale Achse -> Weltachse
            ax = max(range(3), key=lambda i: abs((w.x, w.y, w.z)[i]))
            f.append(masse[ax] / ((e.x, e.y, e.z)[ax] * 2))
        a.set_actor_scale3d(unreal.Vector(sc.x * f[0], sc.y * f[1], sc.z * f[2]))
    o, e = a.get_actor_bounds(False)
    x, y, z = mitte_unten
    dz = (oben - (o.z + e.z)) if oben is not None else (z - (o.z - e.z))
    a.set_actor_location(a.get_actor_location() + unreal.Vector(x + VX - o.x, y - o.y, dz), False, False)
    return a


def kasten():
    for x in (-55, 55):                                                     # Eckpfosten
        for y in (-45, 45):
            setz(BA + "1", (x, y, 0), (8, 8, 85))
    for i, z in enumerate((5, 23, 41, 59)):                                  # je Seite vier Bretter, 5 cm Lücke
        for y in (-47, 47):
            setz(BA + str(i % 2), (0, y, z), (118, 3, 13), rot=(0, 90, 0))
        for x in (-57, 57):
            setz(BA + str((i + 1) % 2), (x, 0, z), (3, 98, 13), rot=(0, 90, 90))


def verschmelzen(name):
    ziel = f"{DEST}/SM_{name}"                                                # Unreal setzt beim Verschmelzen selbst „SM_“ davor
    if eal.does_asset_exist(ziel):
        eal.delete_asset(ziel)
    mm = unreal.MeshMergingSettings()
    ns = mm.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", True)
    mm.set_editor_property("nanite_settings", ns)
    mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
    opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/{name}", mesh_merging_settings=mm)
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(teile, opt)
    teile.clear()
    sm = unreal.load_asset(ziel)
    bs = sm.get_editor_property("body_setup")
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    sm.set_editor_property("body_setup", bs)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
    b = sm.get_bounding_box()
    print(f"{TAG} {name}: {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, {sm.get_num_triangles(0)} Dreiecke")


kasten()                                                                      # leer: nur der Kasten (S7even 30.10.: „leer nix drin“)
verschmelzen("AshCompost_Leer")
kasten()                                                                      # voll: Kasten mit Erdhügel
teile.append(eas.spawn_actor_from_object(haufen, unreal.Vector(0, 0, 0)))
verschmelzen("AshCompost_001")
