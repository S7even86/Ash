"""Wälder im neuen Tal (Spec 2026-10-04-neues-tal-design.md, Lageplan v2): Westwald (Wildnis), Südostwald (Wölfe), Nordostwald.
Malt nur fällbare Ernte-Bäume (S7even 04.10.: "alle Bäume fällen", "unterschiedliche Bäume als Ressourcen-BP"): MAE-Eichen a–f,
MGE-Fichte (grün), MGE-Fichten 01–03 (grün), Buchen (Tools/add_brushify_trees.py) – je Wald eine eigene Mischung.
InstancedFoliageActor.add_instances (landet in den Foliage-Speichern der WP-Zellen). Spart Orte, Wege (roads.json), Fluss und
steile Hänge aus. Mehrfach ausführbar: entfernt vorher die Instanzen der schon gepflanzten Typen (Start-Bäume sind Blueprints).
Aufruf: ue_remote.py "G:/Game/Tools/plant_valley_forests.py" --project Ash --timeout 60   (L_AshValley offen, kein Play)"""
import json
import math
import random
import unreal

TAG = "ASH-WALD"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
M = 100.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
RES = "/Game/Ash/Items/Resources/FT_AshTree_"
# Art: (Foliage-Typen, Skalierung von/bis) – Brushify-Nadelbäume sind klein (6–13 m) und werden größer gesetzt
SPECIES = {"Eiche": (["Oak", "Oak_b", "Oak_c", "Oak_d", "Oak_e", "Oak_f"], (0.75, 1.1)),
           "Fichte": (["Spruce", "SpruceValley_02", "SpruceValley_03"], (0.85, 1.25)),
           "Buche": (["Beech_01", "Beech_02", "Beech_03", "Beech_04"], (0.85, 1.15)),
           "Kiefer": (["Pine_01", "Pine_02", "Pine_03"], (1.6, 2.2)),
           "Tanne": (["Fir_01", "Fir_02", "Fir_03"], (1.7, 2.4))}
RETIRED = []      # Brushify-Nadelbäume waren kurz ausgemustert, sind seit der Render-Umstellung (Lumen/HW-RT) wieder drin
FTS = {}
for art, (names, sc) in list(SPECIES.items()):
    have = [unreal.load_asset(RES + n) for n in names if unreal.EditorAssetLibrary.does_asset_exist(RES + n)]
    if have:
        FTS[art] = (have, sc)
DONE = "G:/Game/Ash/Saved/Valley/plant_tree_types.json"
rnd = random.Random(4102026)
wpl = unreal.WorldPartitionBlueprintLibrary      # alle Gelände-/Foliage-Teile laden (sonst Absturz in add_instances, 04.10.)
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])

# Wälder: (Name, Mitte X/Y m, Halbachsen m, Drehung°, Anzahl, Eichen-Anteil)
FORESTS = [("Westwald", (-36, -625), (600, 245), 0, 3000, 0.45),
           ("Suedostwald", (-650, 643), (210, 200), 0, 1000, 0.7),
           ("Nordostwald", (707, 686), (150, 160), 0, 600, 0.5)]
# Freiflächen: (X, Y, Radius m)
KEEP_OUT = [(571, 321, 125), (339, -89, 60), (-400, 107, 75), (186, 607, 60), (-521, -600, 34), (707, -607, 38),
            (36, -614, 22), (357, -757, 14), (-71, -482, 34), (321, 426, 30), (564, 157, 25), (-593, -371, 20)]
PLAY = (-950, 836, -821, 829)
river = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))
try:      # Wege aus place_valley_roads.py
    ROAD_PTS = [(r["width"], p[0], p[1]) for r in json.load(open("G:/Game/Ash/Saved/Valley/roads.json")).values() for p in r["points"]]
except Exception:
    ROAD_PTS = []


def river_dist(x, y):
    return min(math.hypot(px - x, py - y) for px, py, _ in river)


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 60000), unreal.Vector(x * M, y * M, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    return t[4].z / M, t[7]            # Aufprallpunkt, Normale


def ok_spot(x, y):
    if not (PLAY[0] + 5 < x < PLAY[1] - 5 and PLAY[2] + 5 < y < PLAY[3] - 5):
        return False
    if any(math.hypot(x - kx, y - ky) < r for kx, ky, r in KEEP_OUT):
        return False
    if any(math.hypot(x - rx, y - ry) < w / 2 + 3 for w, rx, ry in ROAD_PTS):
        return False
    return river_dist(x, y) > 18


# Mischungen (Anteile) je Wald / Wiese
MIX = {"Westwald": {"Eiche": 4, "Fichte": 3, "Buche": 3, "Kiefer": 2, "Tanne": 1},
       "Suedostwald": {"Eiche": 5, "Buche": 4, "Fichte": 1},
       "Nordostwald": {"Fichte": 4, "Kiefer": 3, "Tanne": 2, "Eiche": 1},
       "Wiese": {"Eiche": 6, "Buche": 2, "Kiefer": 2}}
def pick(mix):
    mix = {k: v for k, v in mix.items() if k in FTS}
    r = rnd.uniform(0, sum(mix.values()))
    for k, v in mix.items():
        r -= v
        if r <= 0:
            return k
    return k


try:
    placed_before = set(json.load(open(DONE)))
except Exception:
    placed_before = {"Oak", "Spruce"}
for n in RETIRED:                     # Instanzen ausgemusterter Arten entfernen (nur wenn sie gepflanzt waren)
    if n in placed_before and unreal.EditorAssetLibrary.does_asset_exist(RES + n):
        unreal.InstancedFoliageActor.remove_all_instances(world, unreal.load_asset(RES + n))
for art, (fts, _) in FTS.items():
    for ft in fts:
        if ft.get_name().replace("FT_AshTree_", "") in placed_before:   # nie auf Typen ohne Instanzen (Absturz 04.10.)
            unreal.InstancedFoliageActor.remove_all_instances(world, ft)
out = {}


def put(art, x, y, z):
    fts, (s0, s1) = FTS[art]
    ft = rnd.choice(fts)
    k = 0.6 if ft.get_name().endswith("Beech_01") else 1.0      # Buche Forest_01 ist 48 m hoch
    s0, s1 = s0 * k, s1 * k
    out.setdefault(ft.get_path_name(), (ft, []))[1].append(
        unreal.Transform(unreal.Vector(x * M, y * M, (z - 0.3) * M), unreal.Rotator(0, 0, rnd.uniform(0, 360)), unreal.Vector(1, 1, 1) * rnd.uniform(s0, s1)))


count = {}
for name, (cx, cy), (ax, ay), rot, n, _ in FORESTS:
    pts, tries = [], 0
    while len(pts) < n and tries < n * 30:
        tries += 1
        u, v = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        x, y = cx + u * ax, cy + v * ay
        if not ok_spot(x, y) or any((x - px) ** 2 + (y - py) ** 2 < 36 for px, py in pts[-400:]):
            continue
        pts.append((x, y))
    steep = 0
    for x, y in pts:
        g = ground(x, y)
        if g is None:
            continue
        if g[1].z < math.cos(math.radians(32)):
            steep += 1
            continue
        art = pick(MIX[name])
        put(art, x, y, g[0])
        count[art] = count.get(art, 0) + 1
    print(f"{TAG} {name}: {len(pts) - steep} Bäume (zu steil {steep})")


def meadow_tree(x, y):
    if not ok_spot(x, y) or any(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2 <= 1.1 for _, (cx, cy), (ax, ay), *_ in FORESTS):
        return
    g = ground(x, y)
    if g is None or g[1].z < math.cos(math.radians(28)):
        return
    art = pick(MIX["Wiese"])
    put(art, x, y, g[0])
    count[art] = count.get(art, 0) + 1


groves = 0
while groves < 70:
    gx, gy = rnd.uniform(PLAY[0] + 30, PLAY[1] - 30), rnd.uniform(PLAY[2] + 30, PLAY[3] - 30)
    if not ok_spot(gx, gy):
        continue
    groves += 1
    r = rnd.uniform(8, 18)
    for _ in range(rnd.randint(5, 12)):
        a, d = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.random())
        meadow_tree(gx + d * math.cos(a), gy + d * math.sin(a))
for _ in range(450):
    meadow_tree(rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:]))
for path, (ft, ts) in out.items():
    unreal.InstancedFoliageActor.add_instances(world, ft, ts)
json.dump(sorted(ft.get_name().replace("FT_AshTree_", "") for ft, ts in out.values() if ts), open(DONE, "w"))
print(f"{TAG} gesamt {sum(count.values())} Bäume: {count}; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
