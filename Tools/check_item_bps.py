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


def bp_mesh(bp):
    # Bauteile aus dem Blueprint-Bauplan (stehen nicht am Klassen-Standardobjekt)
    b = unreal.load_asset(bp)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sds.k2_gather_subobject_data_for_blueprint(b):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None and o.get_name().startswith("AshMesh") and o.static_mesh:
            return o.static_mesh
    return None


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

    def tick(dt):
        st["t"] += dt
        if not st["done"] and st["t"] >= 8.0:
            st["done"] = True
            try:
                for name, p in HAND.items():
                    check_hand(name, p)
            except Exception as e:
                err(f"Ausnahme {e}")
            les.editor_request_end_play()
        if st["done"] and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")

    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} Play gestartet (2 Spieler)")
