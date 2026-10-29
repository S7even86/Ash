# Vorrat in Ash zusammensetzen (Kapitel 16, S7even 29.10.: Vorrat statt ESRPG-Kühlschrank, Entwurf „Passt so“).
# Vorratsregal aus Megascans-Balken (MedievalGameEnvironment WornWoodenBeamA: vier Pfosten, drei Böden, Querholz vorn oben), darauf
#   unten zwei Getreidesäcke (Modular_MedievalTown_WI) und ein Jutekrug (Megascans), Mitte drei Tonkrüge (ModularLostRuinKit) und ein
#   Weidenkorb (FantasyInterior01), oben ein Käselaib (Dungeon Tavern), ein Sack (FantasyInterior01), Holzschalen (Megascans);
#   vorn hängen zwei Zwiebelzöpfe und ein Knoblauchzopf (FantasyInterior01), rechts steht ein Fass (Megascans).
# Alles am Weltursprung zu SM_AshLarder_001 verschmelzen (Pivot unten Mitte, Vorderseite -Y), Nanite an, Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_vorrat.py" --timeout 600
import unreal

TAG = "ASH-VORRAT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/Items/Larder"
V = "/Game/Vendor/"
M = V + "MedievalGameEnvironment/Megascans/3D_Assets/"
F = V + "FantasyInterior01/Meshes/"
T = V + "Modular_MedievalTown_WI/Meshes/Props/"
L = V + "ModularLostRuinKit/Models/Props/"
BA = M + "WornWoodenBeamA/SM_WornWoodenBeamA_0"
VX = -27.0                                                                   # Gruppe (Regal + Fass) um den Ursprung legen
teile = []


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


for x in (-72, 72):                                                          # Pfosten
    for y in (-19, 19):
        setz(BA + "1", (x, y, 0), (8, 8, 175))
for z in (25, 80, 135):                                                      # Böden
    setz(BA + "0", (0, 0, z), (160, 46, 5), rot=(0, 90, 0))
setz(BA + "1", (0, -19, 168), (160, 7, 7), rot=(0, 90, 0))                  # Querholz vorn oben für die Zöpfe
setz(T + "SM_GrainBag_1", (-40, 0, 30), s=0.62)                             # unten
setz(T + "SM_GrainBag_1", (8, 2, 30), s=0.55, rot=(0, 0, 40))
setz(M + "JuteJug/SM_JuteJug", (52, 0, 30), s=0.9)
for x, n, h in ((-55, "SM_Jar1", 34), (-28, "SM_Jar3", 28), (-2, "SM_Jar2", 38)):   # Mitte
    setz(L + n, (x, 3, 85), hoehe=h)
setz(F + "SM_Basket_01", (45, 0, 85), s=0.6)
setz(V + "Dungeon/Medieval_Tavern_Props/Meshes/SM_Cheese", (-38, 0, 140), s=0.42, rot=(0, 0, 20))   # oben
setz(F + "SM_Bag_01", (20, 0, 140), s=0.8)
setz(M + "WoodenBowls/SM_WoodenBowls_00", (55, 0, 140))
for x, n, sc in ((-45, "SM_Onions_01", 0.62), (-15, "SM_Garlic_01", 0.75), (30, "SM_Onions_02", 0.6)):   # Zöpfe am Querholz
    setz(F + n, (x, -25, 0), s=sc, oben=168)
setz(M + "WoodenBarrelA/SM_WoodenBarrelA", (115, -5, 0))

ziel = f"{DEST}/SM_AshLarder_001"                                            # Unreal setzt beim Verschmelzen selbst „SM_“ davor
if eal.does_asset_exist(ziel):
    eal.delete_asset(ziel)
mm = unreal.MeshMergingSettings()
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshLarder_001", mesh_merging_settings=mm)
unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(teile, opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen: {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, {len(sm.static_materials)} Slots")
