"""Schilf an Flussufer und Teichrand (04.10., S7even: "Dann importiere das Schilf"; Typen aus Tools/add_reed_collectables.py).
Die Uferlinie wird gemessen statt geschätzt: entlang der sichtbaren Wasser-Spline (WaterBodyRiver, alle 6 m) und rund um den Teich
(Ash_Teich, alle 4°) wird quer nach außen gelaufen, bis das Gelände über dem Wasserspiegel liegt. Dort Grüppchen aus 4-9 Halmen,
zwischen 0,8 m im Wasser und 1,5 m an Land (Gelände höchstens 0,25 m unter / 0,8 m über dem Wasser). Lückenhaft wie in der Natur
(ca. 55 % der Uferstellen). Brücke, Steg, Mühle und Wege bleiben frei.
Aufruf: ue_remote.py "G:/Game/Tools/place_reeds.py [probe]" --project Ash --timeout 900   (L_AshValley offen, kein Play)"""
import json
import math
import random
import sys
import unreal

TAG = "ASH-SCHILF"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
PROBE = len(sys.argv) > 1 and sys.argv[1] == "probe"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()])   # alle Teile laden (Foliage-Absturz 04.10.)
rnd = random.Random(4102033)
KEEP_OUT = [(564, 157, 22), (-593, -371, 18), (321, 426, 28)]       # Brücke, Steg, Wassermühle
ROAD_PTS = [(r["width"], p[0], p[1]) for r in json.load(open("G:/Game/Ash/Saved/Valley/roads.json")).values() for p in r["points"]]
actors = eas.get_all_level_actors()
# Spur nur gegen das Gelände: Wasser (Fluss, Teich) und Foliage werden ignoriert
# BP_AshWaterVolume (Wasser-Session, 04.10.): Box "WaterSurface" auf Spiegelhöhe, blockt Visibility im Spiel -> ebenfalls ignorieren
IGNORE = [a for a in actors if a.get_class().get_name() in ("WaterBodyRiver", "InstancedFoliageActor", "BP_AshWaterVolume_C")
          or a.get_actor_label() == "Ash_Teich"]


def height(x, y):
    """Geländehöhe in m (Wasser/Foliage ignoriert); None, wenn etwas anderes (Haus, Brücke) im Weg ist."""
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 80000), unreal.Vector(x * M, y * M, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, IGNORE, unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    if t[9] and t[9].get_class().get_name() in ("Landscape", "LandscapeStreamingProxy"):
        return t[4].z / M
    return None


def free(x, y):
    if any(math.hypot(x - kx, y - ky) < r for kx, ky, r in KEEP_OUT):
        return False
    return not any(abs(x - rx) < 15 and math.hypot(x - rx, y - ry) < w / 2 + 2 for w, rx, ry in ROAD_PTS)


def shore(cx, cy, dx, dy, wz, start, stop):
    """vom Wasser (cx,cy) in Richtung (dx,dy) laufen; erste Stelle, an der das Gelände über dem Wasserspiegel wz liegt"""
    d = start
    while d < stop:
        h = height(cx + dx * d, cy + dy * d)
        if h is not None and h > wz:
            return d
        d += 0.5
    return None


fts = {v: unreal.load_asset(f"/Game/Ash/Items/Resources/FT_AshCollectable_Reed_{v}") for v in ("A", "B", "C")}
# Seerosen (nur Deko, keine Kollision) auf dem Teich: Kopie der ESRPG-Vorlage wie in scatter_valley_ground.py
LILY = "/Game/Vendor/MS_Aquatic/3D_Plants/Hardy_Water_Lily_00/uc2kajgia_Var"
for v, var in (("L1", "2_LOD0_2"), ("L2", "5_LOD0_5"), ("L3", "6_LOD0_6")):
    path = f"/Game/Ash/World/Regions/Valley/FT_Tal_Seerose_{v}"
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Grass_001", path)
    ft = unreal.load_asset(path)
    ft.set_editor_property("mesh", unreal.load_asset(LILY + var))
    ft.set_editor_property("component_class", unreal.FoliageInstancedStaticMeshComponent.static_class())
    iv = unreal.Int32Interval()
    iv.min, iv.max = 6000, 9000
    ft.set_editor_property("cull_distance", iv)
    ft.set_editor_property("affect_distance_field_lighting", True)
    bi = ft.get_editor_property("body_instance")
    bi.set_editor_property("collision_profile_name", "NoCollision")
    ft.set_editor_property("body_instance", bi)
    unreal.EditorAssetLibrary.save_loaded_asset(ft, False)
    fts[v] = ft
DONE = "G:/Game/Ash/Saved/Valley/reed_types.json"
try:
    placed_before = set(json.load(open(DONE)))
except Exception:
    placed_before = set()
for v, ft in fts.items():
    if v in placed_before:            # nie auf Typen ohne Instanzen (Absturz 04.10.)
        unreal.InstancedFoliageActor.remove_all_instances(world, ft)
out = {v: [] for v in fts}
stats = {"Ufer": 0, "Gruppen": 0}


def cluster(sx, sy, nx, ny, wz):
    """Grüppchen um den Uferpunkt (sx,sy); (nx,ny) zeigt vom Wasser weg"""
    stats["Gruppen"] += 1
    for _ in range(rnd.randint(4, 9)):
        off = rnd.uniform(-0.8, 1.5)
        side = rnd.uniform(-2.5, 2.5)
        x, y = sx + nx * off - ny * side, sy + ny * off + nx * side
        h = height(x, y)
        if h is None or not (wz - 0.25 <= h <= wz + 0.8) or not free(x, y):   # nicht untergetaucht (Bild 04.10.)
            continue
        out[rnd.choice("AABC")].append(unreal.Transform(unreal.Vector(x * M, y * M, (h - 0.05) * M),
                                                         unreal.Rotator(roll=rnd.uniform(-4, 4), pitch=rnd.uniform(-4, 4), yaw=rnd.uniform(0, 360)),
                                                         unreal.Vector(1, 1, 1) * rnd.uniform(1.0, 1.6)))


k = 0.05 if PROBE else 1.0
# Fluss: sichtbare Wasser-Spline
rivers = [a for a in actors if a.get_class().get_name() == "WaterBodyRiver"]
for r in rivers:
    sp = r.get_water_spline()
    length = sp.get_spline_length()
    s = 0.0
    while s < length * k:
        p = sp.get_location_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD)
        t = sp.get_direction_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD)
        cx, cy, wz = p.x / M, p.y / M, p.z / M
        nl = math.hypot(t.x, t.y) or 1.0
        for sgn in (1, -1):
            nx, ny = -t.y / nl * sgn, t.x / nl * sgn
            d = shore(cx, cy, nx, ny, wz, 2.0, 30.0)
            if d is None:
                continue
            stats["Ufer"] += 1
            if rnd.random() < 0.55:
                cluster(cx + nx * d, cy + ny * d, nx, ny, wz)
        s += 600.0
# Teich (Wasserfläche Ash_Teich)
ponds = [a for a in actors if a.get_actor_label() == "Ash_Teich"]
for pond in ponds:
    c = pond.get_actor_location()
    cx, cy, wz = c.x / M, c.y / M, c.z / M
    for deg in range(0, 360, 4 if not PROBE else 40):
        nx, ny = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        d = shore(cx, cy, nx, ny, wz, 1.0, 45.0)
        if d is None:
            continue
        stats["Ufer"] += 1
        if rnd.random() < 0.6:
            cluster(cx + nx * d, cy + ny * d, nx, ny, wz)
        # Seerosen-Inseln auf dem Wasser, 3-12 m vom Ufer, wo der Teich mindestens 0,4 m tief ist
        if rnd.random() < 0.35:
            d_in = rnd.uniform(3, 12)
            lx, ly = cx + nx * (d - d_in), cy + ny * (d - d_in)
            for _ in range(rnd.randint(3, 8)):
                x, y = lx + rnd.uniform(-2, 2), ly + rnd.uniform(-2, 2)
                h = height(x, y)
                if h is not None and h < wz - 0.4:
                    out[rnd.choice(["L1", "L1", "L2", "L3"])].append(unreal.Transform(unreal.Vector(x * M, y * M, wz * M + 1),
                        unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360)), unreal.Vector(1, 1, 1) * rnd.uniform(0.8, 1.2)))
for v, ts in out.items():
    if ts:
        unreal.InstancedFoliageActor.add_instances(world, fts[v], ts)
json.dump(sorted(v for v, ts in out.items() if ts), open(DONE, "w"))
print(f"{TAG} {'PROBE ' if PROBE else ''}Flüsse {len(rivers)}, Teiche {len(ponds)}, Uferstellen {stats['Ufer']}, Gruppen {stats['Gruppen']}, "
      f"Halme { {v: len(ts) for v, ts in out.items()} }; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
