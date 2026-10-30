# Wasserspeicher in Ash zusammensetzen (Kapitel 16, S7even 29.10.: Stationen bekommen eigene Modelle). Regenfänger wie die ESRPG-Vorlage,
# aber glaubwürdig: eine Lederhaut (Tools/blender/make_wasserspeicher.py, Brushify-Zeltleder MI_Leather_02) an vier Balkenpfosten gespannt
# (hinten 200 cm, vorn 160 cm, Megascans WornWoodenBeamA, oben je ein Querbalken), hängt zur Mitte durch und leitet in ein offenes Fass
# (S7even: „Fass ohne Deckel“ → Ultimate Farming SM_GreenHouse_Barrel) mit Wasserfläche (Brushify-Eimerwasser MI_WoodenBucket_Water, S7even: kein ESRPG-Wasser). Kein Beiwerk am Boden (S7even 29.10. beim Mörser).
# Alles am Weltursprung zu SM_AshWaterStorage_001 verschmelzen (Pivot unten Mitte, Vorderseite −Y), Nanite an, Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_wasserspeicher.py" --timeout 600
import unreal

TAG = "ASH-WASSERSPEICHER"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/Items/WaterStorage"
V = "/Game/Vendor/"
M = V + "MedievalGameEnvironment/Megascans/3D_Assets/"
LEDER = V + "Brushify/DesignPacks/Fantasy/Buildings/Geometry/Tents/Tent_02/MI_Leather_02"
BA = M + "WornWoodenBeamA/SM_WornWoodenBeamA_0"
VX = 0.0
teile = []

MATS = {"M_Leder": LEDER}
FASS = V + "UltimateFarming/Meshes/SM_GreenHouse_Barrel"                      # offenes Fass (S7even 29.10.: „Fass ohne Deckel“, Sichtung Nr. 131)
WASSER = V + "Brushify/DesignPacks/Fantasy/Props/WoodenBucket/MI_WoodenBucket_Water"
modelle = {}
for n in ("SM_AshWaterStorage_Haut",):
    t = unreal.AssetImportTask()
    for k, v in (("filename", f"G:/Game/Tools/blender/out/{n}.fbx"), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
        t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    m = unreal.load_asset(f"{DEST}/{n}")
    if not m:
        raise RuntimeError(f"{TAG}: {n} nicht importiert")
    mats = list(m.static_materials)
    for sl in mats:
        sl.material_interface = unreal.load_asset(next(v for k, v in MATS.items() if k[2:] in str(sl.material_slot_name)))
    m.set_editor_property("static_materials", mats)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    modelle[n] = m
for a in eal.list_assets(DEST, recursive=False):                              # vom FBX mitgebrachte Leer-Materialien
    if a.split(".")[0].split("/")[-1] in MATS:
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


for x in (-80, 80):                                                         # Pfosten: hinten hoch, vorn niedriger
    setz(BA + "1", (x, 70, 0), (10, 10, 204))
    setz(BA + "0", (x, -50, 0), (10, 10, 164))
setz(BA + "0", (0, 70, 190), (176, 9, 9), rot=(0, 90, 0))                   # Querbalken oben
setz(BA + "1", (0, -50, 150), (176, 9, 9), rot=(0, 90, 0))
fass = setz(FASS, (0, -8, 0))                                                 # offenes Fass unter der Ablaufstelle
fo, fe = fass.get_actor_bounds(False)
w = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cylinder"), unreal.Vector(fo.x, fo.y, (fo.z + fe.z) - 18))   # Wasserfläche 18 cm unter dem Rand
w.set_actor_scale3d(unreal.Vector(fe.x * 2 * 0.8 / 100, fe.y * 2 * 0.8 / 100, 0.01))
w.static_mesh_component.set_material(0, unreal.load_asset(WASSER))
teile.append(w)
teile.append(eas.spawn_actor_from_object(modelle["SM_AshWaterStorage_Haut"], unreal.Vector(0, 0, 0)))   # Haut: Punkte schon in Ash-Lage

ziel = f"{DEST}/SM_AshWaterStorage_001"                                       # Unreal setzt beim Verschmelzen selbst „SM_“ davor
if eal.does_asset_exist(ziel):
    eal.delete_asset(ziel)
mm = unreal.MeshMergingSettings()
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshWaterStorage_001", mesh_merging_settings=mm)
unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(teile, opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen: {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, {len(sm.static_materials)} Slots")
