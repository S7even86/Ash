# Mühlstein in Ash zusammensetzen (Kapitel 16, S7even 30.10.: „Passt, bau das alles so“, Mühlstein aus Granit wie Mörser).
#  1. Mahlsteine und Griff Tools/blender/out/SM_AshMillstone_{Steine,Griff}.fbx (Tools/blender/make_muehlstein.py) -> /Game/Ash/Items/Millstone/,
#     Steine = Brushify MI_Stone_02 (Granit), Griff = Brushify MI_Wood_Brown.
#  2. Hackklotz: Brushify-Stamm S_WoodenLog_01 aufgestellt, 60 cm breit und 48 cm hoch, Mahlsteine obendrauf, Griff am Rand des Läufers.
#  3. Alles am Weltursprung zu SM_AshMillstone_001 verschmelzen (Pivot unten Mitte), Nanite an, Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_muehlstein.py" --timeout 600
import unreal

TAG = "ASH-MUEHLSTEIN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/Items/Millstone"
V = "/Game/Vendor/"
M = V + "MedievalGameEnvironment/Megascans/3D_Assets/"
B = V + "Brushify/DesignPacks/"
MATS = {"SM_AshMillstone_Steine": B + "Medieval/Buildings/Materials/Stone/MI_Stone_02", "SM_AshMillstone_Griff": B + "MasterMaterial/Presets/Wood/MI_Wood_Brown"}
VX = 0.0
teile = []

for n, mat in MATS.items():
    t = unreal.AssetImportTask()
    for k, v in (("filename", f"G:/Game/Tools/blender/out/{n}.fbx"), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
        t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    sm = unreal.load_asset(f"{DEST}/{n}")
    if not sm:
        raise RuntimeError(f"{TAG}: {n} nicht importiert")
    mats = list(sm.static_materials)
    for sl in mats:
        sl.material_interface = unreal.load_asset(mat)
    sm.set_editor_property("static_materials", mats)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                              # vom FBX mitgebrachte Leer-Materialien
    if a.split(".")[0].split("/")[-1] in ("M_Stein", "M_Holz"):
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


setz(B + "Fantasy/Props/WoodenLogs/S_WoodenLog_01", (0, 0, 0), (60, 60, 48), rot=(90, 0, 0))   # Hackklotz: Stamm aufgestellt
setz(DEST + "/SM_AshMillstone_Steine", (0, 0, 47))
setz(DEST + "/SM_AshMillstone_Griff", (21, 0, 71))                            # steht oben am Rand des Läufers

ziel = f"{DEST}/SM_AshMillstone_001"                                             # Unreal setzt beim Verschmelzen selbst „SM_“ davor
if eal.does_asset_exist(ziel):
    eal.delete_asset(ziel)
mm = unreal.MeshMergingSettings()
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshMillstone_001", mesh_merging_settings=mm)
unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(teile, opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen: {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, {len(sm.static_materials)} Slots")
