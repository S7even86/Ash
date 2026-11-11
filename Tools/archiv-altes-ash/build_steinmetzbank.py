# Steinmetzbank in Ash zusammensetzen (Kapitel 16, S7even 29.10.: „in guter Quali“, Stein = Granit).
#  1. Werksteine Tools/blender/out/SM_AshMason_{Roh,Glatt,Splitter}.fbx (Tools/blender/make_steinbloecke.py) -> /Game/Ash/Items/MasonBench/,
#     Material Brushify MI_Stone_02 (dunkler Granit; Wahl aus drei Proben 29.10.), Splitter heller MI_Stone1 (frischer Bruch).
#  2. Schwere Bank aus Megascans-Balken (MedievalGameEnvironment): Platte aus drei WornWoodenBeamA (Oberkante 75 cm), vier Beine und
#     ein Längsriegel ebenfalls aus WornWoodenBeamA (B ist zu hell). Darauf der rohe Block, Meißel und Fäustel (ArtisanToolsPack), Splitter davor am Boden,
#     rechts zwei fertige Blöcke gestapelt und einer daneben.
#  3. Alles am Weltursprung zu SM_AshMasonBench_001 verschmelzen (Pivot unten Mitte, Arbeitsseite -Y), Nanite an, Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_steinmetzbank.py" --timeout 600
import unreal

TAG = "ASH-STEINMETZBANK"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/Items/MasonBench"
M = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/"
ART = "/Game/Vendor/ArtisanToolsPack/Meshes/"
GRANIT = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_02"
HELL = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Well/MI_Stone1"            # frische Bruchflächen der Splitter, Granit wirkte dort wie Kohle
VX = -30.0                                                                   # ganze Gruppe so verschieben, dass sie um den Ursprung liegt

# --- 1. Werksteine importieren -----------------------------------------------------------------------------------------
for n in ("SM_AshMason_Roh", "SM_AshMason_Glatt", "SM_AshMason_Splitter"):
    t = unreal.AssetImportTask()
    for k, v in (("filename", f"G:/Game/Tools/blender/out/{n}.fbx"), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
        t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    sm = unreal.load_asset(f"{DEST}/{n}")
    if not sm:
        raise RuntimeError(f"{TAG}: {n} nicht importiert")
    mats = list(sm.static_materials)
    for s in mats:
        s.material_interface = unreal.load_asset(HELL if n.endswith("Splitter") else GRANIT)
    sm.set_editor_property("static_materials", mats)
    eal.save_loaded_asset(sm, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                              # vom FBX mitgebrachtes Leer-Material
    if a.split(".")[0].split("/")[-1] == "M_Stein":
        eal.delete_asset(a.split(".")[0])

# --- 2. Teile setzen ---------------------------------------------------------------------------------------------------
teile = []


def setz(pfad, mitte_unten, masse=None, rot=(0, 0, 0)):
    """Teil so setzen, dass seine Hülle mit der Mitte ihrer Unterseite bei mitte_unten liegt; masse = Zielmaße (x, y, z) in Weltrichtung."""
    a = eas.spawn_actor_from_object(unreal.load_asset(pfad), unreal.Vector(0, 0, 0), unreal.Rotator(*rot))
    teile.append(a)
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
    a.set_actor_location(a.get_actor_location() + unreal.Vector(x + VX - o.x, y - o.y, z - (o.z - e.z)), False, False)
    return a


for i, y in enumerate((-20, 0, 20)):                                          # Platte, Oberkante 75 cm
    setz(M + f"WornWoodenBeamA/SM_WornWoodenBeamA_0{i % 2}", (0, y, 56), (160, 20, 19), rot=(0, 90, 0))
for x in (-62, 62):                                                           # Beine
    for y in (-19, 19):
        setz(M + "WornWoodenBeamA/SM_WornWoodenBeamA_01", (x, y, 0), (20, 20, 56))
setz(M + "WornWoodenBeamA/SM_WornWoodenBeamA_00", (0, 0, 14), (130, 14, 14), rot=(0, 90, 0))   # Längsriegel
setz(DEST + "/SM_AshMason_Roh", (-25, 0, 75), rot=(0, 0, 8))                  # Werkstück
setz(ART + "IronChisel_Mesh", (30, -12, 75), rot=(0, 90, 20))                 # Meißel liegt
setz(ART + "IronChiselHammer_Mesh", (45, 12, 75), rot=(0, 90, -15))           # Fäustel liegt
setz(DEST + "/SM_AshMason_Splitter", (-10, -58, 0))                           # Abschlag vor der Bank
setz(DEST + "/SM_AshMason_Glatt", (122, -8, 0), rot=(0, 0, 90))               # fertige Blöcke rechts
setz(DEST + "/SM_AshMason_Glatt", (124, -6, 26), rot=(0, 0, 84))
setz(DEST + "/SM_AshMason_Glatt", (126, 34, 0), rot=(0, 0, 97))

# --- 3. Verschmelzen ---------------------------------------------------------------------------------------------------
ziel = f"{DEST}/SM_AshMasonBench_001"                                         # Unreal setzt beim Verschmelzen selbst „SM_“ davor
if eal.does_asset_exist(ziel):
    eal.delete_asset(ziel)
mm = unreal.MeshMergingSettings()
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshMasonBench_001", mesh_merging_settings=mm)
unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(teile, opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen: {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, Slots {[str(x.material_interface.get_name()) for x in sm.static_materials]}")
