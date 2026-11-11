# Prüfung Gegenstands-BPs (Plan 2026-10-08). Teil 1 ohne Play: jede Zeile aus item_bps_plan zeigt auf den Ash-BP, Modell-Spalte
# leer, Versatz neutral; der BP hat ein eigenes Modell (AshMesh) und kein ESRPG-Ersatzmodell (DefaultStaticMesh leer).
# Teil 2 (Play, 2 Spieler): siehe unten. Aufruf: Tools/run_check.sh Tools/check_item_bps.py ASH-ITEMBPCHECK
#                           nur Teil 1: ue_remote.py "G:/Game/Tools/check_item_bps.py --table" --timeout 120
import csv, io, sys, unreal
TAG = "ASH-ITEMBPCHECK"
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
errs = []


def err(t):
    errs.append(t); print(f"{TAG} FEHLER {t}")


def table(path):
    dt = unreal.load_asset(path)
    return {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}


def cls_ref(bp):
    n = bp.split("/")[-1]
    return f"/Script/Engine.BlueprintGeneratedClass'{bp}.{n}_C'"


def bp_comps(bp):
    # Bauteile aus dem Blueprint-Bauplan (stehen nicht am Klassen-Standardobjekt); geerbte zuerst die des Kinds
    b = unreal.load_asset(bp)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(b):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), sdl.get_object_for_blueprint(d, b))
    return out


def bp_mesh(bp, comp="AshMesh"):
    c = bp_comps(bp).get(comp)
    return c.static_mesh if c is not None else None


ut = table("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
for name, p in HAND.items():
    if not unreal.EditorAssetLibrary.does_asset_exist(p["bp"]):
        err(f"{name}: BP fehlt {p['bp']}"); continue
    if bp_mesh(p["bp"]) is None:
        err(f"{name}: BP hat kein Modell (AshMesh)")
    cdo = unreal.get_default_object(unreal.load_asset(p["bp"]).generated_class())
    if cdo.get_editor_property("DefaultStaticMesh") is not None:
        err(f"{name}: DefaultStaticMesh = {cdo.get_editor_property('DefaultStaticMesh').get_path_name()} (soll leer)")
    if p.get("keep_skeleton"):
        # Bogen: ESRPG-Skelett aktiv (Pfeil-Socket), aber nicht gezeichnet
        sk = bp_comps(p["bp"]).get("SkeletalMeshComponent")
        if sk is None or sk.hidden_in_game or sk.get_editor_property("render_in_main_pass") or sk.cast_shadow:
            err(f"{name}: Skelett muss aktiv und ungezeichnet sein (hidden_in_game aus, render_in_main_pass aus, kein Schatten)")
    for row in p["rows"]:
        r = ut.get(row)
        if not r:
            err(f"{name}: Zeile {row} fehlt"); continue
        if r["UsableItemClass"] != cls_ref(p["bp"]):
            err(f"{row}: Klasse {r['UsableItemClass']} statt {p['bp']}")
        if r["StaticMesh"] not in ("", "None"):
            err(f"{row}: StaticMesh noch gesetzt ({r['StaticMesh']})")
        if r["RelativeTransform"] != NEUTRAL_UT:
            err(f"{row}: Versatz nicht neutral")
bt = table("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
for row, p in STATIONS.items():
    r = bt.get(row)
    if not r:
        err(f"{row}: Zeile fehlt"); continue
    if r["Class"] != cls_ref(p["bp"]):
        err(f"{row}: Klasse {r['Class']}")
    m = bp_mesh(p["bp"], "StaticMesh")
    if m is None or "/EasySurvivalRPG/" in m.get_path_name():
        err(f"{row}: BP-Modell {m.get_path_name() if m else None}")
    if row == "Building_Chest":   # kleine Truhe: seit 31.10. mit Vorschau aus der Tabelle (setup_truhen.py), Spalte = BP-Modell
        if m and m.get_name() not in r["StaticMesh"]:
            err(f"{row}: StaticMesh-Spalte {r['StaticMesh'].split('.')[-1]} (soll {m.get_name()})")
    elif r["StaticMesh"] not in ("", "None"):
        err(f"{row}: StaticMesh-Spalte {r['StaticMesh'].split('.')[-1]} (soll leer, Vorschau nutzt die Klasse)")
    if r["CorrectMeshTransform"] != NEUTRAL_UT:
        err(f"{row}: CorrectMeshTransform nicht neutral")
    for n, c in bp_comps(p["bp"]).items():
        if isinstance(c, unreal.SkeletalMeshComponent) and c.get_skeletal_mesh_asset():
            err(f"{row}: Skelett-Modell im BP {n}={c.get_skeletal_mesh_asset().get_name()}")
print(f"{TAG} Teil 1: {len(HAND)} Hand-Gegenstände, {len(STATIONS)} Stationen geprüft, {len(errs)} Fehler")
# --- Teil 3: aufgestellte Stationen auf der geladenen Karte tragen kein eigenes (altes) Modell ---
# Nur die gerade geladene Karte, kein Kartenwechsel, nichts speichern (L_AshTests_V2 hat ungespeicherte Arbeit von S7even; Tal wird
# am Schluss neu gebaut). Fehlt ein Modell oder ist ein ESRPG-Modell eingetragen, steckt eine Karten-Überschreibung im Actor.
_ew = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
_n = 0
for row, p in STATIONS.items():
    want = bp_mesh(p["bp"], "StaticMesh").get_path_name().split(".")[0]   # Quelle ist der BP
    for a in unreal.GameplayStatics.get_all_actors_of_class(_ew, unreal.load_asset(p["bp"]).generated_class()):
        _n += 1
        ms = [c.static_mesh.get_path_name().split(".")[0] for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
        if want not in ms or any("/EasySurvivalRPG/" in m for m in ms):
            err(f"{_ew.get_name()} {a.get_actor_label()}: Modelle {ms} statt {want.split('/')[-1]}")
print(f"{TAG} Teil 3: {_n} aufgestellte Stationen auf {_ew.get_name()} geprüft")
if "--table" in sys.argv:
    print(f"{TAG} {'PASSED' if not errs else 'FAILED'} (nur Teil 1 + 3)")

# --- Teil 2 (Play, 2 Spieler): Modell + Flamme der Hand-Gegenstände in Server- und Mitspieler-Welt ---
# Ausrüsten unnötig: ESRPG legt für jeden Schnellleisten-Gegenstand (Fackel = Lichtplatz) schon beim Start den Actor an.
if "--table" not in sys.argv:
    import json
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError(f"{TAG}: Play läuft schon")
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    # Spielerzahl UND Netzmodus nur für den Lauf setzen (S7even stellt für Koop-Tests übers Hauptmenü auf Standalone, 10.10.)
    before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
    st = {"t": 0.0, "done": False}

    def check_hand(name, p):
        cls = unreal.load_asset(p["bp"]).generated_class()
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            role = "Server" if unreal.GameplayStatics.get_game_mode(w) else "Mitspieler"
            actors = list(unreal.GameplayStatics.get_all_actors_of_class(w, cls))
            if not actors:
                err(f"{name}: kein Actor ({role})"); continue
            for a in actors:
                ms = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
                paths = [c.static_mesh.get_path_name() for c in ms]
                # Bögen tragen seit dem Bogen-Kapitel ein Skelett-Modell (AshBogenSK)
                if p.get("keep_skeleton"):
                    paths += [c.get_skeletal_mesh_asset().get_path_name() for c in a.get_components_by_class(unreal.SkeletalMeshComponent)
                              if c.get_name() == "AshBogenSK" and c.get_skeletal_mesh_asset() and c.is_visible() and not c.hidden_in_game]
                if not paths or any("/EasySurvivalRPG/" in m for m in paths):
                    err(f"{name}: Modell ({role}) = {paths}")
                if name == "Torch" and ms:
                    fire = [c for c in a.get_components_by_class(unreal.ParticleSystemComponent)]
                    # Spitze = Mitte der Deckfläche des Modells, in die Welt gerechnet (die Fackel steht in der Hand schräg)
                    b = ms[0].static_mesh.get_bounding_box()
                    top = unreal.MathLibrary.transform_location(ms[0].get_world_transform(),
                                                                unreal.Vector((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, b.max.z))
                    d = fire[0].get_world_location().distance(top) if fire else None
                    print(f"{TAG} {name} ({role}): Modell {paths[0].split('.')[-1]}, Flamme {d if d is None else round(d, 1)} cm von der Spitze")
                    if d is None or d > 8:
                        err(f"Torch: Flamme {d} cm von der Spitze ({role})")
                    lights = [c for c in a.get_components_by_class(unreal.PointLightComponent) if c.is_visible()]
                    dl = min((c.get_world_location().distance(top) for c in lights), default=None)
                    if dl is None or dl > 20:
                        err(f"Torch: Licht {dl} cm von der Spitze ({role})")

    # Stationen: vor dem Play aufgestellt (Handle muss vor BeginPlay stehen, Muster check_building_meshes), dazu eine Vorschau
    # der Werkbank (Built = False, so spawnt sie ESRPGs Aufstell-Weg); nach dem Play wieder entfernt
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    bdt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
    spawned = []
    for a in unreal.GameplayStatics.get_all_actors_with_tag(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), unreal.Name("AshPruefItemBP")):
        eas.destroy_actor(a)   # Reste eines abgebrochenen Laufs
    with unreal.ScopedEditorTransaction("AshPruefung"):
        for i, (row, p) in enumerate(list(STATIONS.items()) + [("Building_Workbench", STATIONS.get("Building_Workbench"))]):
            if p is None:
                continue
            a = eas.spawn_actor_from_class(unreal.load_asset(p["bp"]).generated_class(), unreal.Vector(2400.0 + 350.0 * i, 2600.0, 100.0), unreal.Rotator(0, 0, 0))
            a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=bdt, row_name=row))
            built = i < len(STATIONS)
            a.set_editor_property("Built", built)
            a.tags = [unreal.Name("AshPruefItemBP"), unreal.Name(f"AshPruefItemBP_{row}{'' if built else '#vorschau'}")]
            spawned.append(a)

    def check_stations():
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            role = "Server" if unreal.GameplayStatics.get_game_mode(w) else "Mitspieler"
            for row, p in STATIONS.items():
                for suffix in ("", "#vorschau") if row == "Building_Workbench" else ("",):
                    found = list(unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name(f"AshPruefItemBP_{row}{suffix}")))
                    if not found:
                        err(f"{row}{suffix}: kein Actor ({role})"); continue
                    a = found[0]
                    sm = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible() and not c.hidden_in_game]
                    paths = [c.static_mesh.get_path_name().split(".")[0] for c in sm]
                    sks = [c.get_skeletal_mesh_asset().get_name() for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset()]
                    want = bp_mesh(p["bp"], "StaticMesh").get_path_name().split(".")[0]
                    if want not in paths or any("/EasySurvivalRPG/" in x for x in paths) or sks:
                        err(f"{row}{suffix} ({role}): Modelle {paths}, Skelett {sks}")
            print(f"{TAG} Stationen ({role}) geprüft")

    # Ausrüsten (Gastgeber): Gegenstand geben (landet im Inventar), in die Schnellleiste legen (wie QuickEquipItem_Server:
    # TryAddItemFromContainer), Platz wählen (TryToSelectHotbarSlot_Server). Jeder Gegenstand zweimal – dazwischen der Lichtplatz (Fackel).
    import re

    def srv():
        return [w for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if unreal.GameplayStatics.get_game_mode(w)][0]

    def host_pm():
        pc = unreal.GameplayStatics.get_player_controller(srv(), 0)
        return pc, [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]

    def slot_rows(c, n=40):
        out = []
        for k in range(n):
            try:
                m = re.search(r'RowName="([^"]*)"', c.call_method("GetItem", (k,)).export_text())
            except Exception:
                break
            out.append(m.group(1) if m and m.group(1) != "None" else "")
        return out

    def item_of(p):
        return p["rows"][0][len("Ash_U_"):]

    TODO = [n for n in HAND if n != "Torch"]

    def give(batch):
        # je Durchgang geben (11.10.: alle auf einmal passten mit den Bögen nicht mehr ins Inventar)
        pc, pm = host_pm()
        pc.call_method("GetInventoryContainer_BPI").call_method("ClearItems")   # vorige Durchgänge raus, sonst ist das Inventar voll
        water = [c for c in pc.get_controlled_pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater"][0]
        for n in batch:
            water.call_method("DebugGiveItem", (item_of(HAND[n]), 1))

    def to_hotbar(batch):
        # Schnellleiste hat 10 Plätze (Lichtplatz = Fackel) -> in Durchgängen zu höchstens 9
        def f():
            give(batch)
            pc, pm = host_pm()
            inv, hb = pc.call_method("GetInventoryContainer_BPI"), pm.get_editor_property("PlayerHotbar")
            for n in batch:
                rows = slot_rows(inv)
                if item_of(HAND[n]) in rows:
                    hb.call_method("TryAddItemFromContainer", (inv, rows.index(item_of(HAND[n])), True))
            hrows = slot_rows(hb, 12)
            st["fackel"] = hrows.index(item_of(HAND["Torch"]))
            for n in batch:
                if item_of(HAND[n]) in hrows:
                    st["slot"][n] = hrows.index(item_of(HAND[n]))
                else:
                    err(f"{n}: nicht in die Schnellleiste gekommen (Schnellleiste {hrows})")
            print(f"{TAG} Schnellleiste {hrows}")
        return f

    def back_to_inv(batch):
        def f():
            pc, pm = host_pm()
            inv, hb = pc.call_method("GetInventoryContainer_BPI"), pm.get_editor_property("PlayerHotbar")
            for n in batch:
                if n in st["slot"]:
                    inv.call_method("TryAddItemFromContainer", (hb, st["slot"].pop(n), True))
        return f

    def select(n):
        def f():
            if n is None or n in st["slot"]:
                host_pm()[1].call_method("TryToSelectHotbarSlot_Server", (st["fackel"] if n is None else st["slot"][n],))
        return f

    def check(n, k):
        def f():
            if n in st["slot"]:
                check_hand(n, HAND[n])
                print(f"{TAG} {n} Runde {k} geprüft")
        return f

    def need_client():
        if all(unreal.GameplayStatics.get_game_mode(w) for w in unreal.EditorLevelLibrary.get_pie_worlds(False)):
            err("keine Mitspieler-Welt – Play muss als Listen-Server mit 2 Spielern laufen")

    STEPS = [(8.0, lambda: (need_client(), check_hand("Torch", HAND["Torch"]), check_stations()))]
    t = 9.5
    for b in range(0, len(TODO), 9):
        batch = TODO[b:b + 9]
        STEPS += [(t, to_hotbar(batch))]
        t += 0.5
        for n in batch:
            for k in (1, 2):
                STEPS += [(t, select(n)), (t + 1.5, check(n, k)), (t + 1.7, select(None))]
                t += 2.5
        STEPS += [(t, back_to_inv(batch))]
        t += 0.5
    STEPS += [(t, None)]
    st["i"], st["slot"] = 0, {}

    def tick(dt):
        st["t"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                if spawned:   # Rückgängig nimmt die Prüfobjekte samt Markierung „ungespeichert“ der Karte zurück
                    unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
                cfg.call_method("SetSectionProperties", (*SEC, json.dumps(before)))
                print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
            return
        when, fn = STEPS[st["i"]]
        if st["t"] < when:
            return
        st["i"] += 1
        try:
            fn() if fn else les.editor_request_end_play()
        except Exception as e:
            err(f"Ausnahme {e}")
            st["i"] = len(STEPS)
            les.editor_request_end_play()

    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} Play gestartet (2 Spieler)")
