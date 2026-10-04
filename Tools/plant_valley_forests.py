"""Wälder im neuen Tal (Spec 2026-10-04-neues-tal-design.md, Lageplan v2): Westwald (Wildnis), Südostwald (Wölfe), Nordostwald.
Malt die erntbaren Foliage-Typen von Ash (FT_AshTree_Oak = MAE-Eiche, FT_AshTree_Spruce = MGE-Fichte) per
InstancedFoliageActor.add_instances (landet in den Foliage-Speichern der WP-Zellen). Spart Orte, Wege, Fluss und steile Hänge aus.
Mehrfach ausführbar: entfernt vorher alle Instanzen dieser zwei Typen in der Karte (Start-Bäume sind Blueprints, bleiben).
Aufruf: ue_remote.py "G:/Game/Tools/plant_valley_forests.py" --project Ash --timeout 60   (L_AshValley offen, kein Play)"""
import json
import math
import random
import unreal

TAG = "ASH-WALD"
MAP = "/Game/Ash/World/Maps/L_AshValley"
M = 100.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
OAK = unreal.load_asset("/Game/Ash/Items/Resources/FT_AshTree_Oak")
SPRUCE = unreal.load_asset("/Game/Ash/Items/Resources/FT_AshTree_Spruce")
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
    return river_dist(x, y) > 18


removed = 0
for ft in (OAK, SPRUCE):
    unreal.InstancedFoliageActor.remove_all_instances(world, ft)
total = 0
for name, (cx, cy), (ax, ay), rot, n, oak_share in FORESTS:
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
    oaks, spruces, steep = [], [], 0
    for x, y in pts:
        g = ground(x, y)
        if g is None:
            continue
        z, nrm = g
        if nrm.z < math.cos(math.radians(32)):
            steep += 1
            continue
        t = unreal.Transform(unreal.Vector(x * M, y * M, (z - 0.3) * M), unreal.Rotator(0, 0, rnd.uniform(0, 360)),
                             unreal.Vector(1, 1, 1) * rnd.uniform(0.85, 1.2))
        (oaks if rnd.random() < oak_share else spruces).append(t)
    if oaks:
        unreal.InstancedFoliageActor.add_instances(world, OAK, oaks)
    if spruces:
        unreal.InstancedFoliageActor.add_instances(world, SPRUCE, spruces)
    total += len(oaks) + len(spruces)
    print(f"{TAG} {name}: {len(oaks)} Eichen, {len(spruces)} Fichten (zu steil ausgelassen {steep}, Versuche {tries})")
# Wiesen (04.10. mittags, "Tal sieht leer aus"): Baumgruppen (5-12 Bäume, Radius 8-18 m) und einzelne Bäume außerhalb der Wälder
oaks, spruces = [], []
def meadow_tree(x, y, share):
    if not ok_spot(x, y) or any(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2 <= 1.1 for _, (cx, cy), (ax, ay), *_ in FORESTS):
        return
    g = ground(x, y)
    if g is None or g[1].z < math.cos(math.radians(28)):
        return
    t = unreal.Transform(unreal.Vector(x * M, y * M, (g[0] - 0.3) * M), unreal.Rotator(0, 0, rnd.uniform(0, 360)),
                         unreal.Vector(1, 1, 1) * rnd.uniform(0.8, 1.3))
    (oaks if rnd.random() < share else spruces).append(t)
groves = 0
while groves < 70:
    gx, gy = rnd.uniform(PLAY[0] + 30, PLAY[1] - 30), rnd.uniform(PLAY[2] + 30, PLAY[3] - 30)
    if not ok_spot(gx, gy):
        continue
    groves += 1
    r = rnd.uniform(8, 18)
    for _ in range(rnd.randint(5, 12)):
        a, d = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.random())
        meadow_tree(gx + d * math.cos(a), gy + d * math.sin(a), 0.75)
for _ in range(450):
    meadow_tree(rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:]), 0.85)
if oaks:
    unreal.InstancedFoliageActor.add_instances(world, OAK, oaks)
if spruces:
    unreal.InstancedFoliageActor.add_instances(world, SPRUCE, spruces)
total += len(oaks) + len(spruces)
print(f"{TAG} Wiesen: {len(oaks)} Eichen, {len(spruces)} Fichten in {groves} Gruppen und einzeln")
print(f"{TAG} gesamt {total} Bäume; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
