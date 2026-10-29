# Schmelzofen als Rennofen in Ash zusammensetzen (Kapitel 16, S7even 29.10.: Schmelzofen bekommt ein neues Modell, Esse gestrichen).
#  1. Schacht Tools/blender/out/SM_AshFurnace_Schacht.fbx (Tools/blender/make_rennofen.py) -> /Game/Ash/Items/Furnace/,
#     Lehm/Russ = MI_AshKiln_Lehm/MI_AshKiln_Russ vom Köhlermeiler. Um 180° gedreht: Schlackenbogen vorn (−Y), Düse links (−X).
#  2. Steinsockel aus MAE-Kleinsteinen in zwei Reihen am Fuß (frei vor dem Bogen und unter der Düse), Schlacke vor dem Bogen
#     (kleine Steine mit Russ-Material), Holzkohlehaufen rechts (Megascans CoalA/CoalB, mit Russ statt des glühenden Kohle-Materials).
#  3. Alles am Weltursprung zu SM_AshFurnace_001 verschmelzen (Pivot unten Mitte), Nanite an, Kollision = Form selbst.
# Feuer und Licht sitzen im BP_AshFurnace (Tools/setup_rennofen.py). Wiederholbar (ersetzt). Speichert an der offenen Karte nichts.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/build_rennofen.py" --timeout 600
import math
import random

import unreal

TAG = "ASH-RENNOFEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
random.seed(9)
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Ash/Items/Furnace"
LEHM, RUSS = (unreal.load_asset(f"/Game/Ash/Items/CharcoalKiln/{n}") for n in ("MI_AshKiln_Lehm", "MI_AshKiln_Russ"))
F = "/Game/Vendor/MAEOakForest/Meshes/Environments/Rocks/"
KLEIN = [unreal.load_asset(F + n) for n in ("SM_Small_Rock_a", "SM_Small_Rock_b", "SM_Small_Rock_c", "SM_Small_Rock_d",
                                             "SM_Mossy_Small_Rock_b", "SM_Mossy_Small_Rock_c")]
M = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/"
H = 175.0
VORN, DUESE = -math.pi / 2, math.pi                                           # nach dem Drehen: Bogen −Y, Düse −X

t = unreal.AssetImportTask()
for k, v in (("filename", "G:/Game/Tools/blender/out/SM_AshFurnace_Schacht.fbx"), ("destination_path", DEST), ("automated", True), ("save", True), ("replace_existing", True)):
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
schacht = unreal.load_asset(f"{DEST}/SM_AshFurnace_Schacht")
if not schacht:
    raise RuntimeError(f"{TAG}: Schacht nicht importiert")
mats = list(schacht.static_materials)
for s in mats:
    s.material_interface = RUSS if "Russ" in str(s.material_slot_name) else LEHM
schacht.set_editor_property("static_materials", mats)
eal.save_loaded_asset(schacht, only_if_is_dirty=False)
for a in eal.list_assets(DEST, recursive=False):                              # vom FBX mitgebrachte Leer-Materialien
    if a.split(".")[0].split("/")[-1] in ("M_Lehm", "M_Russ"):
        eal.delete_asset(a.split(".")[0])

akt = [eas.spawn_actor_from_object(schacht, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 180))]


def radius(z):                                                                # wie make_rennofen.py
    tt = z / H
    return 46 - 20 * tt ** 1.15 + 3 * math.sin(math.pi * min(1.0, tt * 1.6))


def stein(theta, z, size, sink=0.55, mat=None, frei=0.0):
    """Feldstein am Schacht: flache Seite zur Wand, sink = Anteil der Dicke in der Wand; frei = Abstand von der Wand (Haufen am Boden)."""
    m = random.choice(KLEIN)
    b = m.get_bounding_box()
    s = size / max(b.max.x - b.min.x, b.max.y - b.min.y)
    sz = s * random.uniform(0.6, 0.85)
    n = unreal.Vector(math.cos(theta), math.sin(theta), 0.15).normal()
    r = radius(z) + frei + (b.max.z - b.min.z) * sz * (0.5 - sink)
    p = unreal.Vector(r * math.cos(theta), r * math.sin(theta), z)
    a = random.uniform(0, 2 * math.pi)
    act = eas.spawn_actor_from_object(m, p - n * ((b.min.z + b.max.z) / 2 * sz), unreal.MathLibrary.make_rot_from_zx(n, unreal.Vector(math.cos(a), math.sin(a), 0.3)))
    act.set_actor_scale3d(unreal.Vector(s * random.uniform(0.95, 1.2), s, sz))
    if mat:
        act.static_mesh_component.set_material(0, mat)
    akt.append(act)


def weg(theta, breite):
    return abs((theta - VORN + math.pi) % (2 * math.pi) - math.pi) < breite or abs((theta - DUESE + math.pi) % (2 * math.pi) - math.pi) < math.radians(14)


for z, lo, hi in ((8, 26, 34), (24, 20, 26)):                                 # Sockel: zwei Reihen, gut sichtbar aus der Wand
    th = random.uniform(0, 0.3)
    while th < 2 * math.pi:
        size = random.uniform(lo, hi)
        if not weg(th, math.radians(26)):
            stein(th, z + random.uniform(-2, 2), size, sink=0.3)
        th += size * 0.66 / radius(z)
for i in range(14):                                                           # Schlacke vor dem Bogen, dunkel
    stein(VORN + random.uniform(-0.45, 0.45), random.uniform(2, 6), random.uniform(7, 13), sink=0.0, mat=RUSS, frei=random.uniform(4, 34))
for i in range(40):                                                           # Holzkohle rechts neben dem Ofen
    r, a = random.random() ** 0.7 * 26, random.uniform(0, 2 * math.pi)
    s = random.uniform(1.8, 2.8)
    k = eas.spawn_actor_from_object(unreal.load_asset(M + ("CoalA/SM_CoalA" if i % 2 else "CoalB/SM_CoalB")),
                                    unreal.Vector(78 + math.cos(a) * r, 18 + math.sin(a) * r, (1 - r / 26) * 9),
                                    unreal.Rotator(random.uniform(0, 360), random.uniform(-30, 30), random.uniform(0, 360)))
    k.set_actor_scale3d(unreal.Vector(s, s, s))
    k.static_mesh_component.set_material(0, RUSS)                              # Megascans-Kohle glüht, der Vorrat daneben nicht
    akt.append(k)

ziel = f"{DEST}/SM_AshFurnace_001"                                            # Unreal setzt beim Verschmelzen selbst „SM_“ davor
if eal.does_asset_exist(ziel):
    eal.delete_asset(ziel)
mm = unreal.MeshMergingSettings()
ns = mm.get_editor_property("nanite_settings")
ns.set_editor_property("enabled", True)
mm.set_editor_property("nanite_settings", ns)
mm.set_editor_property("pivot_type", unreal.MeshMergePivotType.WORLD_ORIGIN)
opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, spawn_merged_actor=False, base_package_name=f"{DEST}/AshFurnace_001", mesh_merging_settings=mm)
unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).merge_static_mesh_actors(akt, opt)
sm = unreal.load_asset(ziel)
bs = sm.get_editor_property("body_setup")
bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
sm.set_editor_property("body_setup", bs)
eal.save_loaded_asset(sm, only_if_is_dirty=False)
b = sm.get_bounding_box()
print(f"{TAG} verschmolzen: {len(akt)} Teile, {[round(v) for v in (b.min.x, b.min.y, b.min.z)]}..{[round(v) for v in (b.max.x, b.max.y, b.max.z)]} cm, "
      f"{sm.get_num_triangles(0)} Dreiecke, Slots {[str(x.material_interface.get_name()) for x in sm.static_materials]}")
