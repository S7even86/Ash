# Köhlermeiler in Ash zusammensetzen (Kapitel 16, S7even 29.10.: Konzeptblatt Lehmkuppel; Steine aus fertigen Modellen statt Blender-Kugeln).
#  1. Kuppel Tools/blender/out/SM_AshCharcoalKiln_Kuppel.fbx (Tools/blender/make_koehlermeiler.py) -> /Game/Ash/Items/CharcoalKiln/,
#     Slot Lehm = eigenes Kind MI_AshKiln_Lehm von Brushify MI_Clay (rotbraun getönt wie im Konzeptblatt, ohne Moos),
#     Slot Russ = MI_AshKiln_Russ (derselbe Lehm fast schwarz).
#  2. Steine: MAE-Oak-Forest-Kleinsteine (Feldsteine 15–35 cm) in drei bis vier dicht gepackten Reihen am Fuß, Gruppen auf der Kuppel, Kranz ums
#     Rauchloch, Rahmen der Bogenöffnung; Verschlussplatte und Sturzsteine der Zuglöcher aus flachen MAE-Felsen. Flache Seite an der Kuppel.
#  3. Alles am Weltursprung zu SM_AshCharcoalKiln_001 verschmelzen (Pivot unten Mitte, Vorderseite +Y wie die Schneiderbank), Nanite an,
#     Kollision = Form selbst.
# Wiederholbar (ersetzt). Speichert an der offenen Karte nichts. Aufruf (Ash-Editor offen, kein Play):
#   ue_remote.py "G:/Game/Tools/build_koehlermeiler.py" --timeout 600
import math
import random

import unreal

TAG = "ASH-KOEHLER"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
random.seed(7)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SRC = "G:/Game/Tools/blender/out/SM_AshCharcoalKiln_Kuppel.fbx"
DEST = "/Game/Ash/Items/CharcoalKiln"
LEHM = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Buildings/Geometry/Houses/Windmill_01/MI_Clay"
F = "/Game/Vendor/MAEOakForest/Meshes/Environments/Rocks/"
KLEIN = [unreal.load_asset(F + n) for n in ("SM_Small_Rock_a", "SM_Small_Rock_b", "SM_Small_Rock_c", "SM_Small_Rock_d",
                                             "SM_Mossy_Small_Rock_b", "SM_Mossy_Small_Rock_c")]
FLACH = unreal.load_asset(F + "SM_Rock_b")       # 160 × 162 × 48, für Platte und Sturzsteine
R, H = 130.0, 120.0
TUER = math.pi / 2                               # Bogenöffnung zeigt nach +Y
ZUG = [math.radians(a) for a in (-145, -35, 35, 145)]

# --- 1. Kuppel importieren, Materialien ------------------------------------------------------------------------------
t = unreal.AssetImportTask()
for k, v in (("filename", SRC), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
kuppel = unreal.load_asset(f"{DEST}/SM_AshCharcoalKiln_Kuppel")
if not kuppel:
    raise RuntimeError(f"{TAG}: Kuppel nicht importiert ({list(t.get_editor_property('imported_object_paths'))})")
def mi(name, eltern, skalare, farbe=None):
    pfad = f"{DEST}/{name}"
    m = unreal.load_asset(pfad) if eal.does_asset_exist(pfad) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, eltern)
    for k, v in skalare.items():
        mel.set_material_instance_scalar_parameter_value(m, k, v)
    if farbe:
        mel.set_material_instance_vector_parameter_value(m, "BaseLayer_Tint", unreal.LinearColor(*farbe, 1.0))
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    return m


lehm = mi("MI_AshKiln_Lehm", unreal.load_asset(LEHM), {"Damage_Amount": 0.0}, (0.40, 0.25, 0.15))
russ = mi("MI_AshKiln_Russ", lehm, {"BaseLayer_Brightness": 0.04})
mats = list(kuppel.static_materials)
for s in mats:
    s.material_interface = russ if "Russ" in str(s.material_slot_name) else lehm
kuppel.set_editor_property("static_materials", mats)
eal.save_loaded_asset(kuppel, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                          # vom FBX mitgebrachte Leer-Materialien
    if a.split(".")[0].split("/")[-1] in ("M_Lehm", "M_Russ"):
        eal.delete_asset(a.split(".")[0])

# --- 2. Steine -------------------------------------------------------------------------------------------------------
akt = [eas.spawn_actor_from_object(kuppel, unreal.Vector(0, 0, 0))]


def surf(theta, z):
    # Normale nicht durch R² teilen: unreal.Vector.normal() gibt bei Länge² < 1e-4 den Nullvektor zurück (Steine lagen dann waagerecht).
    r = R * math.sqrt(max(0.0, 1 - (z / H) ** 2))
    p = unreal.Vector(r * math.cos(theta), r * math.sin(theta), z)
    return p, unreal.Vector(p.x, p.y, p.z * (R / H) ** 2).normal()


def front(x, z):
    r = R * math.sqrt(max(0.0, 1 - (z / H) ** 2))
    return surf(math.atan2(math.sqrt(max(0.0, r * r - x * x)), x), z)


def setzen(mesh, p, n, scale, quer=None):
    """Mesh mit lokaler Z-Achse entlang n an p; quer = lokale X-Achse (sonst zufällig um n gedreht)."""
    if quer is None:
        a = random.uniform(0, 2 * math.pi)
        quer = unreal.Vector(math.cos(a), math.sin(a), 0.3)
    a = eas.spawn_actor_from_object(mesh, p, unreal.MathLibrary.make_rot_from_zx(n, quer))
    a.set_actor_scale3d(scale)
    akt.append(a)


def stein(p, n, size, sink=0.65):
    """Feldstein, flache Seite an der Kuppel; sink = Anteil der Dicke im Lehm."""
    m = random.choice(KLEIN)
    b = m.get_bounding_box()
    s = size / max(b.max.x - b.min.x, b.max.y - b.min.y)
    sz = s * random.uniform(0.6, 0.8)
    dicke = (b.max.z - b.min.z) * sz
    mitte = p + n * (dicke * (0.5 - sink))
    setzen(m, mitte - n * ((b.min.z + b.max.z) / 2 * sz), n, unreal.Vector(s * random.uniform(0.95, 1.2), s, sz))


def frei(theta, z, extra=0.0):
    d = lambda a, b: abs((a - b + math.pi) % (2 * math.pi) - math.pi)
    if z < 100 and d(theta, TUER) < math.radians(21) + extra:
        return False
    return not (z < 38 and any(d(theta, a) < math.radians(9) + extra for a in ZUG))


for z, lo, hi, dichte in ((9, 28, 36, 1.0), (30, 24, 32, 1.0), (50, 18, 26, 0.8), (66, 14, 20, 0.35)):
    th = random.uniform(0, 0.2)
    while th < 2 * math.pi:
        size = random.uniform(lo, hi)
        zz = z + random.uniform(-2.5, 2.5)
        if frei(th, zz) and random.random() < dichte:
            stein(*surf(th, zz), size)
        th += size * 0.62 / (R * math.sqrt(1 - (z / H) ** 2))
for _ in range(8):                                                         # Gruppen auf der Kuppel
    t0, z0 = random.uniform(0, 2 * math.pi), random.uniform(70, 100)
    if not frei(t0, z0, math.radians(8)):
        continue
    for _ in range(random.randint(4, 6)):
        z = z0 + random.uniform(-10, 10)
        stein(*surf(t0 + random.uniform(-12, 12) / (R * math.sqrt(1 - (z / H) ** 2)), z), random.uniform(9, 14), sink=0.65)
for i in range(8):                                                         # Kranz ums Rauchloch
    a = 2 * math.pi * i / 8 + random.uniform(-0.1, 0.1)
    p = unreal.Vector(17 * math.cos(a), 17 * math.sin(a), H * math.sqrt(1 - (17 / R) ** 2))
    stein(p, unreal.Vector(p.x, p.y, p.z * (R / H) ** 2).normal(), random.uniform(12, 14), sink=0.6)
for x in (-32, 32):                                                        # Rahmen der Bogenöffnung
    for z in (12, 27, 42):
        stein(*front(x + random.uniform(-1.5, 1.5), z), random.uniform(18, 21), sink=0.6)
for i in range(7):
    a = math.radians(5 + 170 * i / 6)
    stein(*front(32 * math.cos(a), 52 + 32 * math.sin(a)), random.uniform(16, 19), sink=0.6)
fb = FLACH.get_bounding_box()
fx, fy, fz = fb.max.x - fb.min.x, fb.max.y - fb.min.y, fb.max.z - fb.min.z
p, n = front(0, 17)                                                        # Verschlussplatte 56 breit, 34 hoch, 14 dick
setzen(FLACH, unreal.Vector(0, p.y + 4, 17) - unreal.Vector(0, 1, 0) * ((fb.min.z + fz / 2) * 14 / fz), unreal.Vector(0, 1, 0),
       unreal.Vector(56 / fx, 34 / fy, 14 / fz), quer=unreal.Vector(1, 0, 0))
for a in ZUG:                                                              # Sturz- und Seitensteine der Zuglöcher
    p, n = surf(a, 24)
    setzen(FLACH, p - n * 3 - unreal.Vector(0, 0, (fb.min.z + fz / 2) * 9 / fz), unreal.Vector(0, 0, 1),
           unreal.Vector(34 / fx, 14 / fy, 9 / fz), quer=unreal.Vector(-math.sin(a), math.cos(a), 0))
    for s in (-1, 1):
        stein(*surf(a + s * 14 / R, 9), random.uniform(13, 15), sink=0.6)

# --- 3. Verschmelzen ---------------------------------------------------------------------------------------------------
ziel = f"{DEST}/SM_AshCharcoalKiln_001"                                   # Unreal setzt beim Verschmelzen selbst „SM_“ davor
for alt in (ziel, f"{DEST}/SM_SM_AshCharcoalKiln_001"):
    if eal.does_asset_exist(alt):
        eal.delete_asset(alt)
mm = unreal.MeshMergingSettings()                                          # Pivot = erstes Teil, die Kuppel am Ursprung
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshCharcoalKiln_001", mesh_merging_settings=mm)
ok = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(akt, opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")                                # Kollision = Form selbst (die Kuppel ist kein Kasten)
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen={ok}: {len(akt)} Teile, {[round(v) for v in (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, Slots {[str(s.material_interface.get_name()) for s in sm.static_materials]}")
