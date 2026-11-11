"""Wald und Ressourcen im Brushify-Tal setzen – nach S7evens Antworten auf die 5 Fragen in
docs/analysis/2026-10-05-wald-ressourcen-vorschlag.md (05.10. nachts vorbereitet; ohne Antworten nur Probelauf).
Quelle: Ash/Saved/Valley/nature_plan.json (Tools/plan_valley_nature.py: Waldzellen 8 m mit Art 1 Laub / 2 Misch / 3 Nadel,
Ressourcen-Stellen je Art).
Regeln (S7even 04.10.): nur fällbare Bäume (FT_AshTree_* -> Tausch gegen BP_AshTree_*), keine Deko-Bäume; Ressourcen = Ash-Foliage
mit Tausch-Blueprint (FT_AshCollectable_*) bzw. Abbau-/Sammel-Blueprints (Stein, Kupfer, Eisen, Lehm).
Je Zelle höchstens ein Baum (Dichte je Waldart), zufällig in der Zelle verschoben; je Ressourcen-Stelle eine kleine Gruppe.
Jeder Punkt wird auf den Boden gemessen; nur Landschaft zählt (nicht auf Häuser, Felsen, Palisaden), Wasser wird ausgelassen.
Modi:
  probe   (Vorgabe) nichts setzen; zählt je Foliage-Typ/Blueprint, Bodentreffer, Ausfälle -> Ash/Saved/Valley/nature_probe.json
  setzen  setzt alles (alte Instanzen dieser Typen vorher entfernt, alte Ash_Res_* ersetzt) und speichert NUR eigene Pakete
Optionen: eichen  (Eichen in Laub- und Mischwald; Frage 2 – erst nach dem Eichen-Brainstorm)
Aufruf: ue_remote.py "G:/Game/Tools/plan_valley_nature.py" ... dann
        ue_remote.py "G:/Game/Tools/place_valley_nature.py [probe|setzen] [eichen]" --project Ash --timeout 120  (Tal offen, kein Play)"""
import json
import math
import random
import sys
import unreal

TAG = "ASH-NATUR"
MAP = "/Game/Ash/World/Maps/L_AshValley"
M = 100.0
MODE = sys.argv[1] if len(sys.argv) > 1 else "probe"
OAKS = "eichen" in sys.argv[2:]
if MODE not in ("probe", "setzen"):
    raise RuntimeError(f"{TAG}: Modus {MODE} unbekannt (probe|setzen)")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
DIRTY_BEFORE = set(p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
PLAN = json.load(open("G:/Game/Ash/Saved/Valley/nature_plan.json"))
CELL = PLAN["zelle_m"]
rnd = random.Random(61026)
R = "/Game/Ash/Items/Resources/"

# Baumarten: Foliage-Typen, Skalierung (Brushify-Nadelbäume sind klein und werden größer gesetzt, wie plant_valley_forests.py)
SPECIES = {"Buche": (["Beech_01", "Beech_02", "Beech_03", "Beech_04"], (0.85, 1.15)),
           "Eiche": (["Oak", "Oak_b", "Oak_c", "Oak_d", "Oak_e", "Oak_f"], (0.75, 1.1)),
           "Fichte": (["Spruce", "SpruceValley_02", "SpruceValley_03"], (0.85, 1.25)),
           "Tanne": (["Fir_01", "Fir_02", "Fir_03"], (1.7, 2.4)),
           "Kiefer": (["Pine_01", "Pine_02", "Pine_03"], (1.6, 2.2))}
# Waldart -> (Bäume je 8-m-Zelle, Mischung). Laub lichter, Nadel dichter.
FOREST = {1: (0.45, {"Buche": 1.0} if not OAKS else {"Buche": 0.55, "Eiche": 0.45}),
          2: (0.55, {"Buche": 0.4, "Fichte": 0.3, "Tanne": 0.3} if not OAKS else {"Buche": 0.25, "Eiche": 0.2, "Fichte": 0.3, "Tanne": 0.25}),
          3: (0.65, {"Fichte": 0.4, "Tanne": 0.3, "Kiefer": 0.3})}
# Ressourcen: Foliage-Typen (Gruppe: Anzahl von/bis, Radius m, Skalierung) oder Blueprints (ein Actor je Stelle)
FOLIAGE_RES = {"Schilf": (["Reed_A", "Reed_B", "Reed_C"], (6, 12), 4.0, (0.9, 1.2)),
               "Gras": (["Grass_A", "Grass_B"], (8, 16), 5.0, (0.9, 1.2)),
               "Busch": (["Bush_S", "Bush_M", "Bush_L"], (1, 3), 3.0, (0.9, 1.15)),
               "Beeren": (["Berry"], (1, 3), 3.0, (0.9, 1.1)),
               "Moos": (["MossValley"], (3, 6), 3.0, (0.8, 1.2)),
               "Brennnessel": (["Nettle"], (3, 6), 2.5, (0.9, 1.1)),
               "Schafgarbe": (["Yarrow"], (2, 5), 3.0, (0.9, 1.1))}
BP_RES = {"Stein": ["BP_AshMine_Stone_01", "BP_AshMine_Stone_02"], "Kupfer": ["BP_AshMine_Copper"], "Eisen": ["BP_AshMine_Iron"],
          "Lehm": ["BP_AshCollectable_Clay"]}


def ft(name, kind):
    a = unreal.load_asset(f"{R}FT_Ash{kind}_{name}")
    if a is None:
        raise RuntimeError(f"{TAG}: fehlt FT_Ash{kind}_{name}")
    return a


def bp(name):
    a = unreal.load_asset(R + name)
    if a is None:
        raise RuntimeError(f"{TAG}: fehlt {name}")
    return a.generated_class()


TREE_FT = {art: [ft(n, "Tree") for n in names] for art, (names, _) in SPECIES.items()}
RES_FT = {k: [ft(n, "Collectable") for n in v[0]] for k, v in FOLIAGE_RES.items()}
RES_BP = {k: [bp(n) for n in v] for k, v in BP_RES.items()}
NOT_LAND = None
stats = {"punkte": 0, "boden": 0, "kein_treffer": 0, "nicht_landschaft": 0, "wasser": 0, "zu_steil": 0}


def ground(x, y, max_slope=38.0):
    """Boden in cm an x/y (m) – nur wenn der erste Treffer von oben Landschaft ist (sonst Haus/Fels/Palisade -> auslassen)."""
    stats["punkte"] += 1
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x * M, y * M, 60000), unreal.Vector(x * M, y * M, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not hit:
        stats["kein_treffer"] += 1
        return None
    t = hit.to_tuple()
    actor, normal = t[9], t[7]
    if actor is None or not isinstance(actor, unreal.LandscapeProxy):
        name = actor.get_class().get_name() if actor else ""
        stats["wasser" if "Water" in name else "nicht_landschaft"] += 1
        return None
    if normal.z < math.cos(math.radians(max_slope)):
        stats["zu_steil"] += 1
        return None
    stats["boden"] += 1
    return t[4], normal


def pick(mix):
    r, acc = rnd.random(), 0.0
    for k, w in mix.items():
        acc += w
        if r <= acc:
            return k
    return list(mix)[-1]


def xform(loc, scale, normal=None, tilt=0.0):
    rot = unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360))
    if normal is not None and tilt > 0:      # kleine Pflanzen leicht zum Hang neigen
        rot = unreal.Rotator(roll=math.degrees(math.atan2(normal.y, normal.z)) * tilt,
                             pitch=-math.degrees(math.atan2(normal.x, normal.z)) * tilt, yaw=rot.yaw)
    return unreal.Transform(unreal.Vector(loc.x, loc.y, loc.z - 15.0), rot, unreal.Vector(scale, scale, scale))


trees, res_fol, res_bp = {}, {}, {}
for x, y, kind in PLAN["waldzellen"]:
    density, mix = FOREST[kind]
    if rnd.random() > density:
        continue
    px, py = x + rnd.uniform(-CELL * 0.4, CELL * 0.4), y + rnd.uniform(-CELL * 0.4, CELL * 0.4)
    g = ground(px, py)
    if g is None:
        continue
    art = pick(mix)
    f = rnd.choice(TREE_FT[art])
    trees.setdefault(f, []).append(xform(g[0], rnd.uniform(*SPECIES[art][1])))
for kind, spots in PLAN["stellen"].items():
    for x, y in spots:
        if kind in FOLIAGE_RES:
            names, (n0, n1), rad, sc = FOLIAGE_RES[kind]
            for _ in range(rnd.randint(n0, n1)):
                a, d = rnd.uniform(0, 2 * math.pi), rad * math.sqrt(rnd.random())
                g = ground(x + math.cos(a) * d, y + math.sin(a) * d)
                if g:
                    res_fol.setdefault(rnd.choice(RES_FT[kind]), []).append(xform(g[0], rnd.uniform(*sc), g[1], 0.5))
        else:
            # Erze/Stein liegen absichtlich an steilen Hängen: im Umkreis von 12 m eine Landschafts-Stelle bis 50° suchen
            g = ground(x, y, 50.0)
            tries = 0
            while g is None and tries < 12:
                a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(3.0, 12.0)
                g = ground(x + math.cos(a) * d, y + math.sin(a) * d, 50.0)
                tries += 1
            if g:
                res_bp.setdefault(kind, []).append((rnd.choice(RES_BP[kind]), g[0]))
            else:
                stats.setdefault("erz_ohne_platz", 0)
                stats["erz_ohne_platz"] += 1

summary = {"modus": MODE, "eichen": OAKS, "boden": stats,
           "baeume": {f.get_name(): len(v) for f, v in sorted(trees.items(), key=lambda kv: kv[0].get_name())},
           "baeume_gesamt": sum(len(v) for v in trees.values()),
           "ressourcen_foliage": {f.get_name(): len(v) for f, v in sorted(res_fol.items(), key=lambda kv: kv[0].get_name())},
           "ressourcen_actors": {k: len(v) for k, v in res_bp.items()}}
json.dump(summary, open("G:/Game/Ash/Saved/Valley/nature_probe.json", "w"), indent=1, ensure_ascii=False)
print(f"{TAG} {MODE}: Bäume {summary['baeume_gesamt']}, Ressourcen-Pflanzen {sum(len(v) for v in res_fol.values())}, "
      f"Abbau/Lehm {summary['ressourcen_actors']}, Boden {stats}")

if MODE == "setzen":
    # alle Gelände-/Foliage-Teile laden (sonst Absturz in add_instances, 04.10.)
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.get_editor_property("guid") for d in wpl.get_actor_descs()
                     if any(k in str(d.get_editor_property("native_class")) for k in ("Landscape", "InstancedFoliageActor"))])
    # alte Instanzen nur von Typen entfernen, die dieses Werkzeug schon gesetzt hat (remove_all_instances auf einem nie gesetzten
    # Typ stürzt ab, 04.10.)
    done_path = "G:/Game/Ash/Saved/Valley/nature_placed.json"
    try:
        done = set(json.load(open(done_path)))
    except OSError:
        done = set()
    for f in [f for fs in list(TREE_FT.values()) + list(RES_FT.values()) for f in fs]:
        if f.get_name() in done:
            unreal.InstancedFoliageActor.remove_all_instances(world, f)
    for f, ts in list(trees.items()) + list(res_fol.items()):
        unreal.InstancedFoliageActor.add_instances(world, f, ts)
    json.dump(sorted(f.get_name() for f, ts in list(trees.items()) + list(res_fol.items()) if ts), open(done_path, "w"))
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("Ash_Res_"):
            eas.destroy_actor(a)
    for kind, items in res_bp.items():
        for k, (cls, loc) in enumerate(items):
            a = eas.spawn_actor_from_class(cls, loc, unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360)))
            a.set_actor_label(f"Ash_Res_{kind}_{k:03d}")
            a.set_folder_path("Ash/Ressourcen")
            a.set_editor_property("is_spatially_loaded", False)    # Speicher-Actors nicht räumlich laden (DEC1)
    mine = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() not in DIRTY_BEFORE]
    print(f"{TAG} gesetzt; gespeichert {unreal.EditorLoadingAndSavingUtils.save_packages(mine, True)}: {len(mine)} eigene Pakete, "
          f"offen gelassen {len(DIRTY_BEFORE)}")
