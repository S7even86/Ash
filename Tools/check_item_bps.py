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
    if r["StaticMesh"] not in ("", "None"):
        err(f"{row}: StaticMesh-Spalte {r['StaticMesh'].split('.')[-1]} (soll leer, Vorschau nutzt die Klasse)")
    if r["CorrectMeshTransform"] != NEUTRAL_UT:
        err(f"{row}: CorrectMeshTransform nicht neutral")
    for n, c in bp_comps(p["bp"]).items():
        if isinstance(c, unreal.SkeletalMeshComponent) and c.get_skeletal_mesh_asset():
            err(f"{row}: Skelett-Modell im BP {n}={c.get_skeletal_mesh_asset().get_name()}")
print(f"{TAG} Teil 1: {len(HAND)} Hand-Gegenstände, {len(STATIONS)} Stationen geprüft, {len(errs)} Fehler")
if "--table" in sys.argv:
    print(f"{TAG} {'PASSED' if not errs else 'FAILED'} (nur Teil 1)")

# --- Teil 2 (Play, 2 Spieler): Modell + Flamme der Hand-Gegenstände in Server- und Mitspieler-Welt ---
# Ausrüsten unnötig: ESRPG legt für jeden Schnellleisten-Gegenstand (Fackel = Lichtplatz) schon beim Start den Actor an.
if "--table" not in sys.argv:
    import json
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if les.is_in_play_in_editor():
        raise RuntimeError(f"{TAG}: Play läuft schon")
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2})))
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
                if not ms or any("/EasySurvivalRPG/" in m for m in paths):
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

    # Stationen: vor dem Play aufgestellt (Handle muss vor BeginPlay stehen, Muster check_building_meshes), dazu eine Vorschau
    # der Werkbank (Built = False, so spawnt sie ESRPGs Aufstell-Weg); nach dem Play wieder entfernt
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    bdt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
    spawned = []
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
                    if p["mesh"] not in paths or any("/EasySurvivalRPG/" in x for x in paths) or sks:
                        err(f"{row}{suffix} ({role}): Modelle {paths}, Skelett {sks}")
            print(f"{TAG} Stationen ({role}) geprüft")

    def tick(dt):
        st["t"] += dt
        if not st["done"] and st["t"] >= 8.0:
            st["done"] = True
            try:
                for name, p in HAND.items():
                    check_hand(name, p)
                check_stations()
            except Exception as e:
                err(f"Ausnahme {e}")
            les.editor_request_end_play()
        if st["done"] and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            for a in spawned:
                eas.destroy_actor(a)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")

    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} Play gestartet (2 Spieler)")
