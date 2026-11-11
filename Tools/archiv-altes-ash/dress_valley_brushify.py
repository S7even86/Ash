"""Tal beleben wie die Brushify-Demo (04.10., S7even: "belebe das Tal, dass es so gut wie bei Brushify aussieht"; Vorbild
Lager Vendor/Brushify/Maps/Fantasy, Bestand per Tools/inspect_map_content.py).
Actors (Ordner, auf-/zuklappbar):  Ash/Natur/Klippen  FantasyCliff_01/02 an steilen Hängen (>30°) im Randbereich, FantasyCliff_03 außerhalb
                                    Ash/Natur/Findlinge  FantasyRock_01/_Var02/_02_Cluster auf Wiesen und im Wald, teils eingegraben
Foliage (FT_Tal_B_*, Kopie ESRPG FT_Grass_001, Distanzfeld an): Brushify Rock_01–06, Scree_01, Pebbles an Hängen und verstreut
Sammel-Büsche (FT_AshCollectable_Bush_S/M/L, Tools/add_bush_collectables.py): Unterholz in den Wäldern, Waldränder, Wiesengruppen
Spart Orte, Wege (roads.json), Fluss und Teich aus. Lädt vorher alle Gelände-/Foliage-Teile. Mehrfach ausführbar.
Aufruf: ue_remote.py "G:/Game/Tools/dress_valley_brushify.py [probe]" --project Ash --timeout 1500   (L_AshValley offen, kein Play)"""
import json
import math
import random
import sys
import unreal

TAG = "ASH-NATUR"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
PROBE = len(sys.argv) > 1 and sys.argv[1] == "probe"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()])   # ALLE Teile laden, sonst bleiben beim Aufräumen Objekte in ungeladenen Zellen liegen (doppelt, 04.10.)
rnd = random.Random(4102029)
B = "/Game/Vendor/Brushify/"
PLAY = (-950, 836, -821, 829)
WORLD = (-1015, 1015, -1015, 1015)              # Landschaft 2041 m, Mitte 0
FORESTS = [((-36, -625), (600, 245)), ((-650, 643), (210, 200)), ((707, 686), (150, 160))]
KEEP_OUT = [(571, 321, 120), (339, -89, 60), (-400, 107, 75), (186, 607, 35), (-521, -600, 34), (707, -607, 38),
            (36, -614, 24), (357, -757, 16), (-71, -482, 38), (321, 426, 30), (564, 157, 24), (-593, -371, 20)]
river = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))
ROAD_PTS = [(r["width"], p[0], p[1]) for r in json.load(open("G:/Game/Ash/Saved/Valley/roads.json")).values() for p in r["points"]]


def river_dist(x, y):
    return min(math.hypot(px - x, py - y) for px, py, _ in river[::2])


def forest_q(x, y):
    return min(math.sqrt(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2) for (cx, cy), (ax, ay) in FORESTS)


def edge_dist(x, y):
    """Abstand zum Rand des Spielbereichs (negativ = außerhalb)"""
    return min(x - PLAY[0], PLAY[1] - x, y - PLAY[2], PLAY[3] - y)


def free(x, y, river_min=16, road_pad=3.0):
    if not (WORLD[0] + 20 < x < WORLD[1] - 20 and WORLD[2] + 20 < y < WORLD[3] - 20):
        return False
    if any(math.hypot(x - kx, y - ky) < r for kx, ky, r in KEEP_OUT):
        return False
    if any(abs(x - rx) < 15 and math.hypot(x - rx, y - ry) < w / 2 + road_pad for w, rx, ry in ROAD_PTS):
        return False
    return river_dist(x, y) > river_min


def ground(x, y):
    top = 80000.0
    for _ in range(6):
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, top), unreal.Vector(x * M, y * M, -60000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not hit:
            return None
        t = hit.to_tuple()
        cls = t[9].get_class().get_name() if t[9] else ""
        if cls in ("Landscape", "LandscapeStreamingProxy"):
            return t[4].z / M, t[7]
        if cls != "InstancedFoliageActor":
            return None
        top = t[4].z - 5
    return None


def slope(n):
    return math.degrees(math.acos(max(-1.0, min(1.0, n.z))))


def tilt(n, k=1.0):
    return -math.degrees(math.atan2(n.x, n.z)) * k, math.degrees(math.atan2(n.y, n.z)) * k


# ---------- Actors: Klippen und Findlinge ----------
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("Ash/Natur"):
        eas.destroy_actor(a)
counts = {}


def spawn_mesh(folder, label, path, x, y, z, yaw, pitch, roll, scale):
    a = eas.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x * M, y * M, z * M), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_mobility(unreal.ComponentMobility.STATIC)
    return a


# Werte aus der Brushify-Demo gemessen (Lager Fantasy.umap, 04.10.): Klippen fast aufrecht an 30–45°-Hängen, sehr groß und tief eingegraben
# Cliff_01: Maßstab Median 5,5, Fuß 18,8 m unter Gelände; Cliff_02: 7,2 / 11,8 m; Cliff_03: 1,4 / 45 m; FantasyRock_01: 0,65 / 2 m
CLIFFS = [(B + "Meshes/Cliffs/Fantasy/FantasyCliff_01/S_FantasyCliff_01", (3.5, 8.0), 3.4, 3.6),
          (B + "Meshes/Cliffs/Fantasy/FantasyCliff_02/S_FantasyCliff_02", (4.0, 9.0), 1.65, 2.0)]   # Pfad, Maßstab, Tiefe je Maßstab, Fußradius je Maßstab


def clear_of(x, y, rad):
    """Fußabdruck frei von Orten, Wegen und Fluss"""
    if any(math.hypot(x - kx, y - ky) < r + rad for kx, ky, r in KEEP_OUT):
        return False
    if any(math.hypot(x - rx, y - ry) < w / 2 + rad + 2 for w, rx, ry in ROAD_PTS):
        return False
    return river_dist(x, y) > 14 + rad


n_cliff, tries = 0, 0
target_cliff = 6 if PROBE else 360
while n_cliff < target_cliff and tries < 80000:
    tries += 1
    x, y = rnd.uniform(*WORLD[:2]), rnd.uniform(*WORLD[2:])
    if edge_dist(x, y) > 160 and math.hypot(x - 707, y + 607) > 110 and math.hypot(x + 521, y + 600) > 80:
        continue                          # nur Randbereich (Berghänge), Ruinen-Hang und Banditen-Anhöhe
    g = ground(x, y)
    if g is None or not (28 < slope(g[1]) < 65):
        continue
    # Gruppe von 2–5 überlappenden Klippen am selben Hang (wie in der Demo: durchgehende Felsbänder)
    for _ in range(1 if PROBE else rnd.randint(2, 5)):
        path, (s0, s1), depth, foot = rnd.choice(CLIFFS)
        sc = rnd.uniform(s0, s1)
        cx, cy = x + rnd.uniform(-1.6, 1.6) * foot * sc, y + rnd.uniform(-1.6, 1.6) * foot * sc
        gg = ground(cx, cy)
        if gg is None or slope(gg[1]) < 22 or not clear_of(cx, cy, foot * sc):
            continue
        spawn_mesh("Ash/Natur/Klippen", f"Klippe_{n_cliff + 1:03d}", path, cx, cy, gg[0] - depth * sc * rnd.uniform(0.85, 1.15),
                   rnd.uniform(0, 360), rnd.uniform(-12, 12), rnd.uniform(-12, 12), sc)
        n_cliff += 1
n_big = 0
target_big = 0 if PROBE else 45
while n_big < target_big and tries < 160000:      # Klippen-Massive nur außerhalb des Spielbereichs an den Bergen
    tries += 1
    x, y = rnd.uniform(*WORLD[:2]), rnd.uniform(*WORLD[2:])
    if edge_dist(x, y) > -25:
        continue
    g = ground(x, y)
    if g is None or slope(g[1]) < 30:
        continue
    sc = rnd.uniform(0.7, 1.8)
    spawn_mesh("Ash/Natur/Klippen", f"Massiv_{n_big + 1:02d}", B + "Meshes/Cliffs/Fantasy/FantasyCliff_03/S_FantasyCliff_03", x, y,
               g[0] - 32 * sc, rnd.uniform(0, 360), rnd.uniform(-10, 10), rnd.uniform(-10, 10), sc)
    n_big += 1
counts["Klippen"], counts["Massive"] = n_cliff, n_big
BOULDERS = [(B + "Meshes/Ground/Fantasy/Rocks/FantasyRock_01/S_FantasyRock_01", (0.35, 1.0), 3.0, 5.0),
            (B + "Meshes/Ground/Fantasy/Rocks/FantasyRock_01/S_FantasyRock_01_Var02", (0.6, 1.8), 0.75, 4.5),
            (B + "Meshes/Ground/Fantasy/Rocks/FantasyRock_02/S_FantasyRock_02_Cluster", (0.6, 1.6), 2.2, 3.0)]
n_b = 0
target_b = 3 if PROBE else 140
while n_b < target_b and tries < 260000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    g = ground(x, y)
    if g is None or slope(g[1]) > 35:
        continue
    path, (s0, s1), depth, foot = rnd.choice(BOULDERS)
    sc = rnd.uniform(s0, s1)
    if not clear_of(x, y, foot * sc):
        continue
    spawn_mesh("Ash/Natur/Findlinge", f"Findling_{n_b + 1:03d}", path, x, y, g[0] - depth * sc * rnd.uniform(0.8, 1.2),
               rnd.uniform(0, 360), 0, 0, sc)
    n_b += 1
counts["Findlinge"] = n_b

# ---------- Foliage: kleine Felsen/Geröll und Sammel-Büsche ----------
FT_DIR = "/Game/Ash/World/Regions/Valley"
PR = B + "Materials/Landscape/ProceduralMeshes/Rocks/"
STONES = {"Rock_01": PR + "Rock_01/S_Rock_01", "Rock_02": PR + "Rock_02/S_Rock_02", "Rock_03": PR + "Rock_03/S_Rock_03",
          "Rock_04": PR + "Rock_04/S_Rock_04", "Rock_05": PR + "Rock_05/S_Rock_05", "Rock_06": PR + "Rock_06/S_Rock_06",
          "Scree_01": PR + "Scree_01/S_Scree_01", "Pebbles_01": PR + "Pebbles_01/S_Pebbles_01"}
fts = {}
for name, mesh_path in STONES.items():
    path = f"{FT_DIR}/FT_Tal_B_{name}"
    if not eal.does_asset_exist(path):
        eal.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Grass_001", path)
    ft = unreal.load_asset(path)
    ft.set_editor_property("mesh", unreal.load_asset(mesh_path))
    ft.set_editor_property("component_class", unreal.FoliageInstancedStaticMeshComponent.static_class())
    ft.set_editor_property("affect_distance_field_lighting", name != "Pebbles_01")
    if name.startswith("Rock"):
        bi = ft.get_editor_property("body_instance")
        bi.set_editor_property("collision_profile_name", "BlockAll")
        ft.set_editor_property("body_instance", bi)
    eal.save_loaded_asset(ft, False)
    fts[name] = ft
for g_ in ("S", "M", "L"):
    fts[f"Busch_{g_}"] = unreal.load_asset(f"/Game/Ash/Items/Resources/FT_AshCollectable_Bush_{g_}")
DONE = "G:/Game/Ash/Saved/Valley/dress_types.json"
try:
    placed_before = set(json.load(open(DONE)))
except Exception:
    placed_before = set()
for n, ft in fts.items():
    if n in placed_before:            # nie auf Typen ohne Instanzen (Absturz 04.10.)
        unreal.InstancedFoliageActor.remove_all_instances(world, ft)
out = {n: [] for n in fts}


def put(name, x, y, scale, max_slope=45, align=0.8, sink=0.05):
    g = ground(x, y)
    if g is None or slope(g[1]) > max_slope:
        return False
    p, r = tilt(g[1], align)
    out[name].append(unreal.Transform(unreal.Vector(x * M, y * M, (g[0] - sink) * M), unreal.Rotator(roll=r, pitch=p, yaw=rnd.uniform(0, 360)),
                                      unreal.Vector(1, 1, 1) * scale))
    return True


ROCKS = ["Rock_01", "Rock_02", "Rock_03", "Rock_04", "Rock_05", "Rock_06"]
k = 0.02 if PROBE else 1.0
# Hänge: Geröllfelder (Gruppen) dort, wo es steiler als 18° ist
groups, tries = 0, 0
while groups < int(900 * k) and tries < 200000:
    tries += 1
    x, y = rnd.uniform(*WORLD[:2]), rnd.uniform(*WORLD[2:])
    if not free(x, y, 18, 2):
        continue
    g = ground(x, y)
    if g is None or not (18 < slope(g[1]) < 50):
        continue
    groups += 1
    for _ in range(rnd.randint(3, 9)):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 7)
        xx, yy = x + d * math.cos(a), y + d * math.sin(a)
        c = rnd.random()
        if c < 0.45:
            put(rnd.choice(ROCKS), xx, yy, rnd.uniform(0.3, 1.1), 55, 0.9, 0.15)
        elif c < 0.8:
            put("Scree_01", xx, yy, rnd.uniform(0.4, 1.2), 55, 1.0, 0.03)
        else:
            put("Pebbles_01", xx, yy, rnd.uniform(1.0, 2.5), 55, 1.0, 0.0)
# verstreute Steine auf Wiesen und im Wald
done, tries = 0, 0
while done < int(1800 * k) and tries < 200000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if free(x, y, 16, 2) and put(rnd.choice(ROCKS), x, y, rnd.uniform(0.2, 0.7), 35, 0.8, 0.12):
        done += 1
# Sammel-Büsche: Unterholz, Waldränder, Wiesengruppen
SIZE = ["Busch_S"] * 5 + ["Busch_M"] * 4 + ["Busch_L"] * 2
done, tries = 0, 0
while done < int(7000 * k) and tries < 300000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    q = forest_q(x, y)
    if q > 1.25 or not free(x, y, 15, 1.5):
        continue
    if put(rnd.choice(SIZE), x, y, rnd.uniform(0.7, 1.4), 35, 0.3, 0.1):
        done += 1
groups, tries = 0, 0
while groups < int(700 * k) and tries < 200000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if forest_q(x, y) < 1.25 or not free(x, y, 15, 2):
        continue
    groups += 1
    for _ in range(rnd.randint(2, 6)):
        put(rnd.choice(SIZE), x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4), rnd.uniform(0.7, 1.3), 30, 0.3, 0.1)
# Waldrand-Saum (wie in der Demo: dichte Büsche am Übergang Wald -> Wiese) und Büsche am Fuß der Findlinge
done, tries = 0, 0
while done < int(3500 * k) and tries < 300000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if not (0.92 < forest_q(x, y) < 1.12) or not free(x, y, 15, 1.5):
        continue
    for _ in range(rnd.randint(1, 3)):
        if put(rnd.choice(SIZE), x + rnd.uniform(-2.5, 2.5), y + rnd.uniform(-2.5, 2.5), rnd.uniform(0.8, 1.5), 35, 0.3, 0.1):
            done += 1
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == "Ash/Natur/Findlinge":
        l = a.get_actor_location()
        o, e = a.get_actor_bounds(False)
        rad = max(e.x, e.y) / M
        for _ in range(rnd.randint(2, 5) if not PROBE else 1):
            ang = rnd.uniform(0, 2 * math.pi)
            put(rnd.choice(SIZE), l.x / M + (rad + 0.5) * math.cos(ang), l.y / M + (rad + 0.5) * math.sin(ang), rnd.uniform(0.8, 1.4), 35, 0.3, 0.1)
for n, ts in out.items():
    if ts:
        unreal.InstancedFoliageActor.add_instances(world, fts[n], ts)
json.dump(sorted(n for n, ts in out.items() if ts), open(DONE, "w"))
counts.update({n: len(ts) for n, ts in out.items() if ts})
print(f"{TAG} {'PROBE ' if PROBE else ''}{counts}; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
