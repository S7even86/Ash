"""Prüfung Ressourcen im neuen Tal (04.10., Tools/place_valley_resources.py). Play:
1. Bestand: je Art genug Abbau-Objekte bzw. Sammel-Instanzen in der Welt.
2. Stein-Fels nahe dem Spieler: 3 Treffer à 40 (HitMine wie ein Spitzhacken-Schlag, Haltbarkeit 120) -> Beute erscheint
   (neue Actors im Umkreis 4 m) und der Fels ist abgebaut (DestructedStage4).
3. Je Sammel-Art die nächste Instanz anfassen (Interact wie die Annäherung) -> Sammel-Actor erscheint.
4. Grasbüschel und Schilf einsammeln: Fasern im Inventar, Büschel/Schilf verschwindet.
5. Großen Busch einsammeln (ESRPG Collect wie der E-Druck): Stöcke (Ash_Stick) im Inventar, Busch wird zum mittleren Busch.
Aufruf: Tools/run_check.sh Tools/check_valley_resources.py ASH-RESCHECK   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-RESCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
R = "/Game/Ash/Items/Resources/"
C = {n: unreal.load_asset(p).generated_class() for n, p in {
    "Stein1": R + "BP_AshMine_Stone_01", "Stein2": R + "BP_AshMine_Stone_02", "Kupfer": R + "BP_AshMine_Copper",
    "Eisen": R + "BP_AshMine_Iron",
    "Lehm": R + "BP_AshCollectable_Clay",
    "PC": "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"}.items()}
KINDS = [("Beeren", "BP_AshInstanced_Berry", "BP_AshCollectable_Berry"), ("Moos", "BP_AshInstanced_Moss", "BP_AshCollectable_Herb_Moss"),
         ("Brennnessel", "BP_AshInstanced_Nettle", "BP_AshCollectable_Herb_Nettle"), ("Schafgarbe", "BP_AshInstanced_Yarrow", "BP_AshCollectable_Herb_Yarrow"),
         ("Busch klein", "BP_AshInstanced_Bush_S", "BP_AshCollectable_Bush_S"), ("Busch mittel", "BP_AshInstanced_Bush_M", "BP_AshCollectable_Bush_M"),
         ("Busch groß", "BP_AshInstanced_Bush_L", "BP_AshCollectable_Bush_L"),
         ("Gras A", "BP_AshInstanced_Grass_A", "BP_AshCollectable_Grass_A"), ("Gras B", "BP_AshInstanced_Grass_B", "BP_AshCollectable_Grass_B"),
         ("Schilf A", "BP_AshInstanced_Reed_A", "BP_AshCollectable_Reed_A"), ("Schilf B", "BP_AshInstanced_Reed_B", "BP_AshCollectable_Reed_B"),
         ("Schilf C", "BP_AshInstanced_Reed_C", "BP_AshCollectable_Reed_C")]
IC = {k: (unreal.load_asset(R + ic).generated_class(), unreal.load_asset(R + h).generated_class()) for k, ic, h in KINDS}
MIN = {"Stein": 40, "Kupfer": 10, "Eisen": 8, "Lehm": 15, "Beeren": 800, "Moos": 300, "Brennnessel": 150, "Schafgarbe": 200, "Busch klein": 3000, "Busch mittel": 2500, "Busch groß": 1200, "Gras A": 1200, "Gras B": 1200, "Schilf A": 800, "Schilf B": 400, "Schilf C": 400}
st = {"t": 0.0, "i": 0, "errs": [], "rock": None, "before": set()}


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def player():
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), C["PC"]) if a.is_locally_controlled()][0]


def near(actor, r):
    return {a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_distance_to(actor) < r * 100}


def census():
    w = world()
    n = {k: len(unreal.GameplayStatics.get_all_actors_of_class(w, C[k])) for k in ("Kupfer", "Eisen", "Lehm")}
    n["Stein"] = len(unreal.GameplayStatics.get_all_actors_of_class(w, C["Stein1"])) + len(unreal.GameplayStatics.get_all_actors_of_class(w, C["Stein2"]))
    for k, (ic, _) in IC.items():
        n[k] = sum(c.get_instance_count() for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
                   for c in ifa.get_components_by_class(ic))
    print(f"{TAG} Bestand {n}")
    for k, v in MIN.items():
        if n.get(k, 0) < v:
            err(f"{k}: nur {n.get(k, 0)} (erwartet mindestens {v}) – Teile der Welt nicht geladen?")


def hit_rock():
    p = player()
    rocks = list(unreal.GameplayStatics.get_all_actors_of_class(world(), C["Stein1"])) + list(unreal.GameplayStatics.get_all_actors_of_class(world(), C["Stein2"]))
    rock = min(rocks, key=lambda r: r.get_distance_to(p))
    st["rock"] = rock
    st["before"] = near(rock, 4)
    for _ in range(3):
        rock.call_method("HitMine", (rock.get_actor_location(), 40.0, p.get_controller()))
    print(f"{TAG} Stein-Fels {rock.get_actor_label() if hasattr(rock, 'get_actor_label') else rock.get_name()} "
          f"({rock.get_distance_to(p) / 100:.0f} m) 3x getroffen")


def hit_ores():
    p = player()
    st["ores"] = []
    for k in ("Kupfer", "Eisen"):
        ore = min(unreal.GameplayStatics.get_all_actors_of_class(world(), C[k]), key=lambda r: r.get_distance_to(p))
        st["ores"].append((k, ore, near(ore, 4)))
        for _ in range(3):
            ore.call_method("HitMine", (ore.get_actor_location(), 40.0, p.get_controller()))


def check_ores():
    for k, ore, before in st["ores"]:
        new = [a.get_class().get_name() for a in near(ore, 4) - before]
        chaos = [n for n in new if "Chaos" in n]
        print(f"{TAG} {k}: abgebaut {ore.get_editor_property('DestructedStage4')}, neue Actors {new[:8]}")
        if not ore.get_editor_property("DestructedStage4") or not any(n == "BP_Item_C" for n in new):
            err(f"{k}: nicht abgebaut oder keine Beute")
        if chaos:
            err(f"{k}: Low-Poly-Splitter erschienen {chaos}")


def check_rock():
    rock = st["rock"]
    new = [a.get_class().get_name() for a in near(rock, 4) - st["before"]]
    done = rock.get_editor_property("DestructedStage4")
    print(f"{TAG} Stein-Fels: abgebaut {done}, neue Actors {new[:10]}")
    if any("Chaos" in n for n in new):
        err("Stein-Fels: Low-Poly-Splitter erschienen")
    if not done:
        err("Stein-Fels nach 120 Schaden nicht abgebaut")
    if not new:
        err("Stein-Fels: keine Beute erschienen")


def touch_plants():
    w = world()
    here = player().get_actor_location()
    for k, (ic, harvest) in IC.items():
        best = None
        for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
            for c in ifa.get_components_by_class(ic):
                for i in range(c.get_instance_count()):
                    d = (c.get_instance_transform(i, True).translation - here).length()
                    if best is None or d < best[0]:
                        best = (d, c, i)
        if not best:
            err(f"{k}: keine Instanz geladen")
            continue
        before = len(unreal.GameplayStatics.get_all_actors_of_class(w, harvest))
        best[1].call_method("Interact", (best[2],))
        after = len(unreal.GameplayStatics.get_all_actors_of_class(w, harvest))
        print(f"{TAG} {k} angefasst ({best[0] / 100:.0f} m): Sammel-Actors {before} -> {after}")
        if after != before + 1:
            err(f"{k}: Anfassen ergab keinen Sammel-Actor")
        if k == "Schilf A":
            st["reed"] = min(unreal.GameplayStatics.get_all_actors_of_class(w, harvest), key=lambda a: a.get_distance_to(player()))
        if k == "Gras A":
            st["grass"] = min(unreal.GameplayStatics.get_all_actors_of_class(w, harvest), key=lambda a: a.get_distance_to(player()))
        if k == "Busch groß":
            st["bush"] = min(unreal.GameplayStatics.get_all_actors_of_class(w, harvest), key=lambda a: a.get_distance_to(player()))
        if k.startswith("Busch"):
            row = unreal.get_default_object(harvest).get_editor_property("LootHandle").row_name
            if str(row) != "Ash_Bush":
                err(f"{k}: Beute {row}, erwartet Ash_Bush (Stöcke)")


def items_text():
    inv = player().get_controller().call_method("GetInventoryContainer_BPI")
    return " ".join(str(i) for i in inv.call_method("GetItemList"))


def fiber():
    inv = player().get_controller().call_method("GetInventoryContainer_BPI")
    txt = [str(i) for i in inv.call_method("GetItemList") if "Component_Fiber" in str(i)]
    return txt


def collect_grass():
    st["fiber_before"] = fiber()
    st["grass"].call_method("Collect", (player().get_controller(),))


def check_grass():
    after = fiber()
    g = st["grass"]
    shown = [c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else None
             for c in g.get_components_by_class(unreal.StaticMeshComponent) if c.is_visible()]
    print(f"{TAG} Grasbüschel gesammelt: Fasern vorher {st['fiber_before'][:1]} nachher {after[:1]}; sichtbare Meshes jetzt {shown}")
    if after == st["fiber_before"]:
        err("Grasbüschel: keine Fasern ins Inventar")
    if any(shown):
        err(f"Grasbüschel nach dem Sammeln noch sichtbar ({shown})")


def collect_reed():
    st["fiber_before2"] = len(" ".join(fiber()))
    st["reed"].call_method("Collect", (player().get_controller(),))


def check_reed():
    r = st["reed"]
    shown = [c.get_editor_property("static_mesh").get_name() if c.get_editor_property("static_mesh") else None
             for c in r.get_components_by_class(unreal.StaticMeshComponent) if c.is_visible()]
    loot = str(unreal.get_default_object(r.get_class()).get_editor_property("LootHandle").row_name)
    print(f"{TAG} Schilf gesammelt: Beute {loot}, Fasern im Inventar {bool(fiber())}, sichtbare Meshes jetzt {shown}")
    if loot != "Ash_Reed" or not fiber():
        err("Schilf: keine Fasern bzw. falsche Beute")
    if any(shown):
        err(f"Schilf nach dem Sammeln noch sichtbar ({shown})")


def collect_bush():
    st["inv_before"] = items_text().count("Ash_Stick")
    st["bush"].call_method("Collect", (player().get_controller(),))


def check_bush():
    b = st["bush"]
    after = items_text()
    meshes = [c.get_editor_property("static_mesh").get_name() for c in b.get_components_by_class(unreal.StaticMeshComponent)
              if c.get_editor_property("static_mesh")]
    print(f"{TAG} Busch gesammelt: Stöcke-Einträge im Inventar {st['inv_before']} -> {after.count('Ash_Stick')}, "
          f"Fasern {'ja' if 'Component_Fiber' in after else 'nein'}, Busch-Mesh jetzt {meshes}")
    if after.count("Ash_Stick") <= st["inv_before"]:
        err(f"Busch: keine Stöcke im Inventar ({after[:300]})")
    if not any("SM_AshBush_M" in m for m in meshes):
        err(f"Busch: nach dem Sammeln nicht zum mittleren Busch geschrumpft ({meshes})")


STEPS = [(8.0, census), (9.0, hit_rock), (9.5, hit_ores), (12.0, check_rock), (12.5, check_ores), (13.0, touch_plants), (14.0, collect_grass), (15.0, check_grass), (15.3, collect_reed), (16.0, check_reed), (16.3, collect_bush), (17.5, check_bush), (18.0, None)]


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e} in {fn.__name__ if fn else 'Ende'}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
