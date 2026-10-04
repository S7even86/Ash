"""Bodendecker im neuen Tal (04.10., S7even: "das Tal sieht leer aus"): Waldboden (Farne, Nieswurz, Sträucher, moosige Felsen,
Stämme, Totholz) in den drei Wäldern, auf den Wiesen Grasbüschel-Flecken, Wegerich, einzelne Sträucher und Felsen, Ufersteine am Fluss.
Meshes aus intakten Packs (MAEOakForest, MedievalGameEnvironment). Foliage-Typen FT_Tal_* unter Ash/World/Regions/Valley
(werden bei Bedarf angelegt; Kleinpflanzen ohne Kollision, mit Ausblend-Abstand). Spart Orte, Fluss, Teich und steile Hänge aus.
Mehrfach ausführbar: entfernt vorher alle Instanzen der FT_Tal_*-Typen (Bäume aus plant_valley_forests.py bleiben).
Aufruf: ue_remote.py "G:/Game/Tools/scatter_valley_ground.py" --project Ash --timeout 300   (L_AshValley offen, kein Play)"""
import json
import sys
import math
import random
import unreal

TAG = "ASH-BODEN"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
FT_DIR = "/Game/Ash/World/Regions/Valley"
TEMPLATE = "/Game/EasySurvivalRPG/FoliageType/FT_Grass_001"
M = 100.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
rnd = random.Random(4102027)
# Alle Gelände- und Foliage-Teile laden: add_instances in nicht geladenen World-Partition-Zellen ließ Unreal abstürzen
# (04.10., ACCESS_VIOLATION 0x658 in Foliage.dll; eine Einzel-Instanz im geladenen Bereich ging)
wpl = unreal.WorldPartitionBlueprintLibrary
_guids = [d.get_editor_property("guid") for d in wpl.get_actor_descs()
          if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))]
wpl.load_actors(_guids)
unreal.log_warning(f"{TAG} {len(_guids)} Gelände-/Foliage-Teile geladen")
MAE = "/Game/Vendor/MAEOakForest/Meshes/Environments/"
MGE = "/Game/Vendor/MedievalGameEnvironment/"

# Name: (Mesh, Kollision, Ausblenden ab m, Skalierung von/bis, an Hang ausrichten)
# Skalierung auf echte Größe (04.10.): Nieswurz_b-Mesh ist 2,3 m breit (sah tropisch aus), Farn 2,7 m breit/1,65 m hoch
KINDS = {
    "Farn_a": (MAE + "GroundPlants/Male_Fern/SM_Male_Fern_a", False, 60, (0.45, 0.75), True),
    "Farn_b": (MAE + "GroundPlants/Male_Fern/SM_Male_Fern_b", False, 60, (0.45, 0.75), True),
    "Nieswurz_a": (MAE + "GroundPlants/Green_Hellebore/SM_Green_Hellebore_a", False, 45, (0.55, 0.85), True),
    "Nieswurz_b": (MAE + "GroundPlants/Green_Hellebore/SM_Green_Hellebore_b", False, 45, (0.22, 0.32), True),
    "Wegerich_a": (MAE + "GroundPlants/Common_Plantago/SM_Common_Plantago_a", False, 35, (0.8, 1.3), True),
    "Wegerich_b": (MAE + "GroundPlants/Common_Plantago/SM_Common_Plantago_b", False, 35, (0.8, 1.3), True),
    "Wegerich_c": (MAE + "GroundPlants/Common_Plantago/SM_Common_Plantago_c", False, 35, (0.8, 1.3), True),
    "Gras": (MAE + "Grass/SM_Grass_a", False, 50, (0.8, 1.4), True),
    "Liguster": (MAE + "Bushes/Mock_Privet/SM_MockPrivet_a", False, 150, (0.7, 1.2), False),
    "Winterbeere_a": (MAE + "Bushes/Common_Winterberry/SM_Winterberry_a", False, 120, (0.7, 1.2), False),
    "Winterbeere_b": (MAE + "Bushes/Common_Winterberry/SM_Winterberry_b", False, 120, (0.7, 1.2), False),
    "Moosfels_a": (MAE + "Rocks/SM_Mossy_Rock_a", True, 250, (0.6, 1.3), True),
    "Moosfels_c": (MAE + "Rocks/SM_Mossy_Rock_c", True, 250, (0.6, 1.3), True),
    "Moosfels_e": (MAE + "Rocks/SM_Mossy_Rock_e", True, 250, (0.6, 1.3), True),
    "Moosstein_a": (MAE + "Rocks/SM_Mossy_Small_Rock_a", False, 80, (0.7, 1.4), True),
    "Moosstein_b": (MAE + "Rocks/SM_Mossy_Small_Rock_b", False, 80, (0.7, 1.4), True),
    "Fels_a": (MAE + "Rocks/SM_Rock_a", True, 300, (0.6, 1.4), True),
    "Fels_c": (MAE + "Rocks/SM_Rock_c", True, 300, (0.6, 1.4), True),
    "Stein_a": (MAE + "Rocks/SM_Small_Rock_a", False, 80, (0.6, 1.5), True),
    "Stein_c": (MAE + "Rocks/SM_Small_Rock_c", False, 80, (0.6, 1.5), True),
    "Moosstamm": (MAE + "Logs/SM_Mossy_Log_a", True, 200, (0.8, 1.1), True),
    "Eichenstamm": (MAE + "Logs/SM_Oak_Log_c", True, 200, (0.8, 1.1), True),
    "Totholz_0": (MGE + "Megascans/3D_Plants/DeadBranches/SM_DeadBranches_00", False, 60, (0.8, 1.2), True),
    "Totholz_1": (MGE + "Megascans/3D_Plants/DeadBranches/SM_DeadBranches_01", False, 60, (0.8, 1.2), True),
    "Stumpf": (MGE + "Megascans/3D_Assets/BrokenTreeStump/SM_BrokenTreeStump", True, 150, (0.8, 1.2), True),
}
# Gebiet: (Arten mit Gewicht, Anzahl Einzelstücke) – Wälder wie plant_valley_forests.py
FORESTS = [((-36, -625), (600, 245)), ((-650, 643), (210, 200)), ((707, 686), (150, 160))]
FOREST_MIX = {"Farn_a": 14, "Farn_b": 14, "Nieswurz_a": 8, "Nieswurz_b": 8, "Liguster": 6, "Winterbeere_a": 4, "Winterbeere_b": 4,
              "Moosfels_a": 2, "Moosfels_c": 2, "Moosfels_e": 2, "Moosstein_a": 5, "Moosstein_b": 5, "Moosstamm": 2, "Eichenstamm": 1.5,
              "Totholz_0": 5, "Totholz_1": 5, "Stumpf": 1.5}
MEADOW_MIX = {"Liguster": 5, "Winterbeere_a": 3, "Winterbeere_b": 3, "Fels_a": 1.5, "Fels_c": 1.5, "Stein_a": 4, "Stein_c": 4,
              "Wegerich_a": 8, "Wegerich_b": 8, "Wegerich_c": 8}
N_FOREST, N_MEADOW, N_GRASS_PATCH, N_BANK = 18000, 14000, 700, 1500
KEEP_OUT = [(571, 321, 125), (339, -89, 60), (-400, 107, 75), (186, 607, 25), (-521, -600, 34), (707, -607, 38),
            (36, -614, 22), (357, -757, 14), (-71, -482, 36), (321, 426, 30), (564, 157, 25), (-593, -371, 20)]
PLAY = (-950, 836, -821, 829)
river = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))
try:      # Wege aus place_valley_roads.py freihalten
    ROAD_PTS = [(r["width"], p[0], p[1]) for r in json.load(open("G:/Game/Ash/Saved/Valley/roads.json")).values() for p in r["points"]]
except Exception:
    ROAD_PTS = []


def river_dist(x, y):
    return min(math.hypot(px - x, py - y) for px, py, _ in river[::2])


def in_forest(x, y):
    return any(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2 <= 1 for (cx, cy), (ax, ay) in FORESTS)


def free(x, y, river_min=14):
    if not (PLAY[0] + 5 < x < PLAY[1] - 5 and PLAY[2] + 5 < y < PLAY[3] - 5):
        return False
    if any(math.hypot(x - kx, y - ky) < r for kx, ky, r in KEEP_OUT):
        return False
    if any(abs(x - rx) < 12 and math.hypot(x - rx, y - ry) < w / 2 + 1 for w, rx, ry in ROAD_PTS):
        return False
    return river_dist(x, y) > river_min


def ground(x, y):
    """Gelände-Höhe; Bäume (Foliage) werden durchstoßen, auf Häusern/Wasser/Blueprints wird nichts gesetzt."""
    top = 60000.0
    for _ in range(4):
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


def foliage_type(name, mesh_path, collide, cull_m):
    path = f"{FT_DIR}/FT_Tal_{name}"
    unreal.log_warning(f"{TAG} Typ {name}")
    # Kopie einer ESRPG-Vorlage wie bei den Ernte-Typen: per Python über die Factory angelegte Foliage-Typen ließen
    # Unreal bei add_instances abstürzen (04.10., zweimal ACCESS_VIOLATION 0x658 in Foliage.dll)
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.duplicate_asset(TEMPLATE, path)
    ft = unreal.load_asset(path)
    ft.set_editor_property("mesh", unreal.load_asset(mesh_path))
    ft.set_editor_property("component_class", unreal.FoliageInstancedStaticMeshComponent.static_class())
    iv = unreal.Int32Interval()
    iv.min, iv.max = int(cull_m * 0.7 * M), int(cull_m * M)
    ft.set_editor_property("cull_distance", iv)
    if not collide:
        bi = ft.get_editor_property("body_instance")
        bi.set_editor_property("collision_profile_name", "NoCollision")
        ft.set_editor_property("body_instance", bi)
        ft.set_editor_property("cast_shadow", True)
    unreal.EditorAssetLibrary.save_loaded_asset(ft, False)
    return ft


DONE = "G:/Game/Ash/Saved/Valley/scatter_ground_types.json"   # Typen, die schon Instanzen in der Karte haben
try:
    placed_before = set(json.load(open(DONE)))
except Exception:
    placed_before = set()
fts = {n: foliage_type(n, p, c, cull) for n, (p, c, cull, _, _) in KINDS.items()}
for n, ft in fts.items():
    if n in placed_before:          # remove_all_instances auf einem Typ ohne Instanzen in der Karte lässt Unreal abstürzen (04.10.)
        unreal.InstancedFoliageActor.remove_all_instances(world, ft)
out = {n: [] for n in KINDS}
steep = 0


def put(name, x, y, max_slope=35):
    global steep
    g = ground(x, y)
    if g is None:
        return
    z, nrm = g
    if nrm.z < math.cos(math.radians(max_slope)):
        steep += 1
        return
    _, _, _, (s0, s1), align = KINDS[name]
    yaw = rnd.uniform(0, 360)
    if align:     # an den Hang kippen: Pitch/Roll aus der Normalen
        pitch = -math.degrees(math.atan2(nrm.x, nrm.z))
        roll = math.degrees(math.atan2(nrm.y, nrm.z))
    else:
        pitch = roll = 0.0
    out[name].append(unreal.Transform(unreal.Vector(x * M, y * M, (z - 0.05) * M), unreal.Rotator(roll, pitch, yaw),
                                      unreal.Vector(1, 1, 1) * rnd.uniform(s0, s1)))


def pick(mix):
    r = rnd.uniform(0, sum(mix.values()))
    for n, w in mix.items():
        r -= w
        if r <= 0:
            return n
    return n


unreal.log_warning(f"{TAG} Typen fertig, berechne Stellen")
# Waldboden
done = 0
while done < N_FOREST:
    (cx, cy), (ax, ay) = rnd.choices(FORESTS, weights=[ax * ay for _, (ax, ay) in FORESTS])[0]
    u, v = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
    if u * u + v * v > 1:
        continue
    x, y = cx + u * ax, cy + v * ay
    done += 1
    if free(x, y):
        put(pick(FOREST_MIX), x, y)
# Wiesen: Einzelstücke in Grüppchen (2-5 im Umkreis von 3 m)
done = 0
while done < N_MEADOW:
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if in_forest(x, y) or not free(x, y):
        continue
    n = pick(MEADOW_MIX)
    for _ in range(rnd.randint(3, 9)):     # Grüppchen bis 5 m
        put(n, x + rnd.uniform(-5, 5), y + rnd.uniform(-5, 5), 30)
        done += 1
# Grasflecken: 30-60 Büschel im Umkreis von 7 m
for _ in range(N_GRASS_PATCH):
    x, y = rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])
    if not free(x, y):
        continue
    for _ in range(rnd.randint(30, 60)):
        a, r = rnd.uniform(0, 2 * math.pi), 7 * math.sqrt(rnd.random())
        put("Gras", x + r * math.cos(a), y + r * math.sin(a), 30)
# Ufersteine 11-16 m von der Flussmitte (Fluss 20 m breit -> Wasserkante ca. 10 m)
for _ in range(N_BANK):
    px, py, _ = rnd.choice(river)
    a = rnd.uniform(0, 2 * math.pi)
    d = rnd.uniform(11, 16)
    x, y = px + d * math.cos(a), py + d * math.sin(a)
    if free(x, y, river_min=10.5):
        put(rnd.choice(["Stein_a", "Stein_c", "Moosstein_a", "Moosstein_b", "Fels_a", "Wegerich_a"]), x, y, 40)

if len(sys.argv) > 1 and sys.argv[1] == "probe":   # erst eine einzelne Instanz (Absturz-Probe), nichts speichern
    n = next(k for k, t in out.items() if t)
    unreal.InstancedFoliageActor.add_instances(world, fts[n], out[n][:1])
    print(f"{TAG} PROBE ok mit {n}")
    raise SystemExit
total = 0
for n, ts in out.items():
    if ts:
        unreal.log_warning(f"{TAG} setze {n} ({len(ts)})")
        unreal.InstancedFoliageActor.add_instances(world, fts[n], ts)
        total += len(ts)
print(f"{TAG} {total} Instanzen: " + ", ".join(f"{n} {len(t)}" for n, t in out.items() if t) + f" (zu steil {steep})")
json.dump(sorted(n for n, t in out.items() if t), open(DONE, "w"))
print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
