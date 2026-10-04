"""Sammelbare Grasbüschel (Fasern) im Tal verteilen (04.10., Typen aus Tools/add_grass_collectables.py).
Grüppchen aus 4-10 Büscheln auf den Wiesen, am Waldrand und am Wegrand, dazu 4 Grüppchen nahe beim Start (erste Fasern in der
ersten Minute). Spart Orte, Wege (roads.json), Fluss und Teich aus. Lädt vorher alle Gelände-/Foliage-Teile. Mehrfach ausführbar.
Aufruf: ue_remote.py "G:/Game/Tools/place_grass_tufts.py [probe]" --project Ash --timeout 900   (L_AshValley offen, kein Play)"""
import json
import math
import random
import sys
import unreal

TAG = "ASH-GRASBUESCHEL"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
PROBE = len(sys.argv) > 1 and sys.argv[1] == "probe"
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
rnd = random.Random(4102031)
PLAY = (-950, 836, -821, 829)
START = (188, 609)
FORESTS = [((-36, -625), (600, 245)), ((-650, 643), (210, 200)), ((707, 686), (150, 160))]
KEEP_OUT = [(571, 321, 120), (339, -89, 60), (-400, 107, 75), (186, 607, 12), (-521, -600, 34), (707, -607, 38),
            (36, -614, 24), (357, -757, 16), (-71, -482, 38), (321, 426, 30), (564, 157, 24), (-593, -371, 20)]
river = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))
ROAD_PTS = [(r["width"], p[0], p[1]) for r in json.load(open("G:/Game/Ash/Saved/Valley/roads.json")).values() for p in r["points"]]


def river_dist(x, y):
    return min(math.hypot(px - x, py - y) for px, py, _ in river[::2])


def forest_q(x, y):
    return min(math.sqrt(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2) for (cx, cy), (ax, ay) in FORESTS)


def road_dist(x, y):
    return min((math.hypot(x - rx, y - ry) - w / 2 for w, rx, ry in ROAD_PTS if abs(x - rx) < 20), default=99.0)


def free(x, y):
    if not (PLAY[0] + 5 < x < PLAY[1] - 5 and PLAY[2] + 5 < y < PLAY[3] - 5):
        return False
    if any(math.hypot(x - kx, y - ky) < r for kx, ky, r in KEEP_OUT):
        return False
    return road_dist(x, y) > 1.5 and river_dist(x, y) > 15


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


fts = {v: unreal.load_asset(f"/Game/Ash/Items/Resources/FT_AshCollectable_Grass_{v}") for v in ("A", "B")}
DONE = "G:/Game/Ash/Saved/Valley/grass_tuft_types.json"
try:
    placed_before = set(json.load(open(DONE)))
except Exception:
    placed_before = set()
for v, ft in fts.items():
    if v in placed_before:            # nie auf Typen ohne Instanzen (Absturz 04.10.)
        unreal.InstancedFoliageActor.remove_all_instances(world, ft)
out = {v: [] for v in fts}


def put(x, y):
    if not free(x, y):
        return False
    g = ground(x, y)
    if g is None or g[1].z < math.cos(math.radians(30)):
        return False
    n = g[1]
    pitch, roll = -math.degrees(math.atan2(n.x, n.z)) * 0.5, math.degrees(math.atan2(n.y, n.z)) * 0.5
    out[rnd.choice("AB")].append(unreal.Transform(unreal.Vector(x * M, y * M, (g[0] - 0.05) * M),
                                                  unreal.Rotator(roll=roll, pitch=pitch, yaw=rnd.uniform(0, 360)),
                                                  unreal.Vector(1, 1, 1) * rnd.uniform(1.2, 1.6)))   # gut erkennbar (Bild 04.10.: bei 0,9-1,3 zu unscheinbar)
    return True


def cluster(x, y, lo=4, hi=10, rad=4.0):
    for _ in range(rnd.randint(lo, hi)):
        a, d = rnd.uniform(0, 2 * math.pi), rad * math.sqrt(rnd.random())
        put(x + d * math.cos(a), y + d * math.sin(a))


k = 0.02 if PROBE else 1.0
# beim Start: 4 Grüppchen 14-30 m entfernt, rundherum verteilt
for i in range(4):
    for _ in range(50):
        a, d = (i + rnd.random()) * math.pi / 2, rnd.uniform(14, 30)
        x, y = START[0] + d * math.cos(a), START[1] + d * math.sin(a)
        if free(x, y):
            cluster(x, y, 6, 10, 3.0)
            break
# Wiesen (außerhalb der Wälder)
n, tries = 0, 0
while n < int(450 * k) and tries < 50000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if forest_q(x, y) > 1.15 and free(x, y):
        cluster(x, y)
        n += 1
# Waldrand und Wegrand
n, tries = 0, 0
while n < int(200 * k) and tries < 50000:
    tries += 1
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if (0.95 < forest_q(x, y) < 1.15 or 1.5 < road_dist(x, y) < 6) and free(x, y):
        cluster(x, y, 3, 7, 3.0)
        n += 1
for v, ts in out.items():
    if ts:
        unreal.InstancedFoliageActor.add_instances(world, fts[v], ts)
json.dump(sorted(v for v, ts in out.items() if ts), open(DONE, "w"))
near_start = sum(1 for ts in out.values() for t in ts if math.hypot(t.translation.x / M - START[0], t.translation.y / M - START[1]) < 35)
print(f"{TAG} {'PROBE ' if PROBE else ''}{ {v: len(ts) for v, ts in out.items()} }, davon {near_start} im Umkreis 35 m vom Start; "
      f"gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
