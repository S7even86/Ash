"""Ressourcen im ganzen neuen Tal (04.10., S7even: "Wie sieht das mit den Steinen und den anderen Ressourcen aus?" – bisher nur am Start).
Abbau als Blueprints (ESRPG-Minen haben keinen Foliage-Weg), Ordner Ash/Ressourcen/<Art>:
  Stein   BP_AshMine_Stone_01/02 (Tools/add_stone_mines.py) – Waldränder, Hänge, Wiesen
  Kupfer  BP_AshMine_Copper – Wildnis im Westen (Y < 0)
  Eisen   BP_Mine_Iron (ESRPG) – Hänge zu den Bergen, Umgebung Ruine/Banditenlager
  Lehm    BP_Collectable_Clay (ESRPG) – Flussufer und Teich
Sammeln als ESRPG-Foliage (FT_AshCollectable_*): Beeren an Waldrändern, Moos im Wald, Brennnessel an Dorf/Hof/Ufer, Schafgarbe
auf Wiesen. Spart Orte, Wege, Fluss und steile Hänge aus. Mehrfach ausführbar (ersetzt Ordner und Foliage-Instanzen dieser Typen).
Aufruf: ue_remote.py "G:/Game/Tools/place_valley_resources.py" --project Ash --timeout 900   (L_AshValley offen, kein Play)"""
import json
import math
import random
import unreal

TAG = "ASH-RES"
MAP = "/Game/Ash/World/Maps/L_AshValley"
M = 100.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen")
wpl = unreal.WorldPartitionBlueprintLibrary
wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                 if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
rnd = random.Random(4102028)
RES = "/Game/Ash/Items/Resources/"
PLAY = (-950, 836, -821, 829)
FORESTS = [((-36, -625), (600, 245)), ((-650, 643), (210, 200)), ((707, 686), (150, 160))]
KEEP_OUT = [(571, 321, 110), (339, -89, 55), (-400, 107, 70), (186, 607, 30), (-521, -600, 30), (707, -607, 35),
            (36, -614, 22), (357, -757, 14), (-71, -482, 36), (321, 426, 28), (564, 157, 22), (-593, -371, 18)]
river = json.load(open("G:/Game/Ash/Saved/Valley/river_points.json"))
ROAD_PTS = [(r["width"], p[0], p[1]) for r in json.load(open("G:/Game/Ash/Saved/Valley/roads.json")).values() for p in r["points"]]
placed_xy = []


def river_dist(x, y):
    return min(math.hypot(px - x, py - y) for px, py, _ in river[::2])


def forest_q(x, y):
    """< 1 im Wald, ~1 am Rand"""
    return min(math.sqrt(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2) for (cx, cy), (ax, ay) in FORESTS)


def free(x, y, river_min=16, spacing=0.0):
    if not (PLAY[0] + 10 < x < PLAY[1] - 10 and PLAY[2] + 10 < y < PLAY[3] - 10):
        return False
    if any(math.hypot(x - kx, y - ky) < r for kx, ky, r in KEEP_OUT):
        return False
    if any(abs(x - rx) < 12 and math.hypot(x - rx, y - ry) < w / 2 + 3 for w, rx, ry in ROAD_PTS):
        return False
    if spacing and any(math.hypot(x - px, y - py) < spacing for px, py in placed_xy):
        return False
    return river_dist(x, y) > river_min


def ground(x, y):
    top = 60000.0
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


# ---------- Abbau (Blueprints) ----------
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("Ash/Ressourcen"):
        eas.destroy_actor(a)
counts = {}


def spawn(folder, label, bp_path, x, y, scale=1.0, max_slope=25):
    g = ground(x, y)
    if g is None or g[1].z < math.cos(math.radians(max_slope)):
        return False
    cls = unreal.load_asset(bp_path).generated_class()
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x * M, y * M, (g[0] - 0.25) * M), unreal.Rotator(0, 0, rnd.uniform(0, 360)))
    if a is None:
        return False
    if scale != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    placed_xy.append((x, y))
    return True


def scatter_bp(art, n, pick_xy, bp_choices, scale=(1.0, 1.0), spacing=25, river_min=16, max_slope=25):
    done, tries = 0, 0
    while done < n and tries < n * 400:
        tries += 1
        x, y = pick_xy()
        if not free(x, y, river_min, spacing):
            continue
        if spawn(f"Ash/Ressourcen/{art}", f"{art}_{done + 1:02d}", rnd.choice(bp_choices), x, y, rnd.uniform(*scale), max_slope):
            done += 1
    counts[art] = done


def anywhere():
    return rnd.uniform(*PLAY[:2]), rnd.uniform(*PLAY[2:])


def forest_edge():
    while True:
        x, y = anywhere()
        if 0.85 < forest_q(x, y) < 1.25:
            return x, y


def west_wild():
    while True:
        x, y = anywhere()
        if y < -150 and forest_q(x, y) > 0.7:
            return x, y


def near_edge():          # Hänge am Rand des Spielbereichs, Ruine, Banditenlager
    c = rnd.random()
    if c < 0.3:
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(40, 120)
        return 707 + r * math.cos(a), -607 + r * math.sin(a)
    if c < 0.5:
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(45, 110)
        return -521 + r * math.cos(a), -600 + r * math.sin(a)
    side = rnd.choice(["n", "s", "w", "e"])
    d = rnd.uniform(15, 80)
    if side == "n":
        return PLAY[1] - d, rnd.uniform(*PLAY[2:])
    if side == "s":
        return PLAY[0] + d, rnd.uniform(*PLAY[2:])
    if side == "w":
        return rnd.uniform(*PLAY[:2]), PLAY[2] + d
    return rnd.uniform(*PLAY[:2]), PLAY[3] - d


def bank():
    while True:
        if rnd.random() < 0.2:      # Teich
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(32, 40)
            return -71 + r * math.cos(a), -482 + r * math.sin(a)
        px, py, _ = rnd.choice(river)
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(13, 18)
        return px + d * math.cos(a), py + d * math.sin(a)


STONE = [RES + "BP_AshMine_Stone_01", RES + "BP_AshMine_Stone_02"]
scatter_bp("Stein", 30, forest_edge, STONE, (0.7, 1.1), spacing=30)
n_before = counts["Stein"]
done, tries = 0, 0
while done < 20 and tries < 8000:                   # weitere Stein-Felsen auf Wiesen und am Rand
    tries += 1
    x, y = anywhere() if rnd.random() < 0.5 else near_edge()
    if free(x, y, 16, 30) and spawn("Ash/Ressourcen/Stein", f"Stein_{n_before + done + 1:02d}", rnd.choice(STONE), x, y, rnd.uniform(0.7, 1.1)):
        done += 1
counts["Stein"] = n_before + done
scatter_bp("Kupfer", 12, west_wild, [RES + "BP_AshMine_Copper"], (1.0, 1.4), spacing=40)
scatter_bp("Eisen", 9, near_edge, ["/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Mine/BP_Mine_Iron"], (1.0, 1.4), spacing=40, max_slope=30)
scatter_bp("Lehm", 18, bank, ["/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Collectable/BP_Collectable_Clay"], spacing=20,
           river_min=12, max_slope=30)

# ---------- Sammeln (Foliage) ----------
FT = {k: unreal.load_asset(RES + f"FT_AshCollectable_{k}") for k in ("Berry", "Moss", "Nettle", "Yarrow")}
DONE = "G:/Game/Ash/Saved/Valley/resource_types.json"
try:
    placed_before = set(json.load(open(DONE)))
except Exception:
    placed_before = set()
for k, ft in FT.items():
    if k in placed_before:          # nie auf Typen ohne Instanzen in der Karte (Absturz 04.10.)
        unreal.InstancedFoliageActor.remove_all_instances(world, ft)
out = {k: [] for k in FT}


def plant(kind, n, pick_xy, cluster=(3, 7), radius=4.0, river_min=14):
    groups, tries = 0, 0
    while len(out[kind]) < n and tries < n * 50:
        tries += 1
        cx, cy = pick_xy()
        if not free(cx, cy, river_min):
            continue
        for _ in range(rnd.randint(*cluster)):
            x, y = cx + rnd.uniform(-radius, radius), cy + rnd.uniform(-radius, radius)
            g = ground(x, y)
            if g is None or g[1].z < math.cos(math.radians(30)):
                continue
            out[kind].append(unreal.Transform(unreal.Vector(x * M, y * M, (g[0] - 0.05) * M), unreal.Rotator(0, 0, rnd.uniform(0, 360)),
                                              unreal.Vector(1, 1, 1) * rnd.uniform(0.85, 1.2)))


def in_forest():
    while True:
        x, y = anywhere()
        if forest_q(x, y) < 0.95:
            return x, y


def settled():           # Dorfrand, Hof, Ufer
    c = rnd.random()
    if c < 0.35:
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(110, 160)
        return 571 + r * math.cos(a), 321 + r * math.sin(a)
    if c < 0.6:
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(70, 120)
        return -400 + r * math.cos(a), 107 + r * math.sin(a)
    return bank()


def meadow():
    while True:
        x, y = anywhere()
        if forest_q(x, y) > 1.15:
            return x, y


plant("Berry", 260, forest_edge, (3, 6), 3.0)
plant("Moss", 360, in_forest, (3, 8), 5.0)
plant("Nettle", 220, settled, (4, 9), 3.5, river_min=13)
plant("Yarrow", 260, meadow, (3, 7), 4.0)
for k, ts in out.items():
    if ts:
        unreal.InstancedFoliageActor.add_instances(world, FT[k], ts)
json.dump(sorted(k for k, ts in out.items() if ts), open(DONE, "w"))
print(f"{TAG} Abbau {counts}; Sammeln " + ", ".join(f"{k} {len(v)}" for k, v in out.items())
      + f"; gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")
