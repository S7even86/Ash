# Prüfung Asset-Leiter Stufe 1, Block B (Tools/building_meshes_plan.py): Bautabelle zeigt die neuen Modelle und Klassen,
# jede Klasse spawnt im Play mit dem neuen Modell, den geplanten Kollisionen/Stützpunkten und ohne Skelett-Mesh.
# Aufruf: Tools/run_check.sh Tools/check_building_meshes.py ASH-BUILDMESHCHECK   (Editor offen, kein Play, Karte L_AshTests_V2)
# Teil 1 (ohne Play): DT_BuildingObjects je Zeile Class/StaticMesh/CorrectMeshTransform wie geplant, Flagge heißt „Flagge“;
#   Baukollision je Kindklasse aus der Überschreibungs-Vorlage (ESRPG entfernt die Box am fertigen Objekt im Play).
# Teil 2 (Play): je Zeile ein Actor der Klasse mit BuildingObjectHandle + Built nahe der Spielfigur: nach 1,5 s zeigt die
#   StaticMesh-Komponente das neue Modell, Skelett-Mesh leer (Werkbank, Truhe), Baukollision/Stützpunkte/Flamme wie geplant.
import csv
import io
import unreal

TAG = "ASH-BUILDMESHCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
errs = []


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


# --- Teil 1: Tabelle ---
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())   # STATIONS: Zeilen mit eigenem Gegenstands-BP
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
rows = {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
for row, p in PLAN.items():
    r = rows.get(row)
    if not r:
        err(f"{row}: Zeile fehlt"); continue
    if p["cls"] and class_ref(p["cls"]) != r["Class"]:
        err(f"{row}: Klasse {r['Class'].split('/')[-1]} statt {p['cls'].split('/')[-1]}")
    if row in STATIONS:
        # Gegenstands-BPs (10.10.): Modell und Lage stehen im Ash-BP (Bauteil StaticMesh), Tabelle leer/neutral
        # Ausnahme kleine Truhe: seit 31.10. mit Vorschau aus der Tabelle (setup_truhen.py), die Lage bleibt neutral
        if (r["StaticMesh"] not in ("", "None") and row != "Building_Chest") or r["CorrectMeshTransform"] != NEUTRAL_UT:
            err(f"{row}: Tabelle hat noch Modell/Lage (soll leer, Modell im BP)")
        m = sdl.get_object_for_blueprint(next(sds.k2_find_subobject_data_from_handle(h) for h in sds.k2_gather_subobject_data_for_blueprint(unreal.load_asset(STATIONS[row]["bp"]))
                                              if getattr(sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)), "get_name", str)().startswith("StaticMesh")),
                                         unreal.load_asset(STATIONS[row]["bp"]))
        rl, rr, rs = m.relative_location, m.relative_rotation, m.relative_scale3d
        got = ((rs.x, rs.y, rs.z), (rl.x, rl.y, rl.z), (rr.roll, rr.pitch, rr.yaw))
        if not m.static_mesh or "/EasySurvivalRPG/" in m.static_mesh.get_path_name():   # Modell/Lage sind Handarbeit im BP
            err(f"{row}: BP-Modell {m.static_mesh.get_name() if m.static_mesh else None} {got}")
    elif mesh_ref(p["mesh"]) != r["StaticMesh"]:
        err(f"{row}: Modell {r['StaticMesh'].split('/')[-1][:40]} statt {p['mesh'].split('/')[-1]}")
    want = transform_text(p["scale"], p["offset"], p["rot"], unreal)
    if row not in STATIONS and r["CorrectMeshTransform"] != want:
        err(f"{row}: CorrectMeshTransform {r['CorrectMeshTransform'][:90]} statt {want[:90]}")
    if p.get("name") and f'"{p["name"]}")' not in r["Name"]:
        err(f"{row}: Name {r['Name'][-30:]} statt {p['name']}")
    if p["cls"] and not eal.does_asset_exist(p["cls"]):
        err(f"{row}: Klasse {p['cls']} fehlt")
items = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
irows = {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(items)))}
if '"Flagge")' not in irows.get("Building_Totem", {}).get("Name", ""):
    err("DT_Items Building_Totem heißt nicht Flagge")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
for row, p in PLAN.items():
    if not p["cls"] or not eal.does_asset_exist(p["cls"]):
        continue
    bp = unreal.load_asset(p["cls"])
    found = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            found.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (d, o))
    for cname, want in p["comps"].items():
        if "extent" not in want:
            continue   # Lage/Flamme/Skelett prüft der Play-Teil
        if cname not in found:
            err(f"{row}: Bauteil {cname} fehlt in {p['cls'].split('/')[-1]}"); continue
        ob = sdl.get_object_for_blueprint(found[cname][0], bp)
        rl, e = ob.get_editor_property("relative_location"), ob.get_editor_property("box_extent")
        if not all(abs(x - y) <= 0.6 for x, y in zip((rl.x, rl.y, rl.z), want["rel"])):
            err(f"{row}: {cname} bei ({rl.x:.0f},{rl.y:.0f},{rl.z:.0f}) statt {want['rel']}")
        if not all(abs(x - y) <= 0.6 for x, y in zip((e.x, e.y, e.z), want["extent"])):
            err(f"{row}: {cname} Ausdehnung ({e.x:.0f},{e.y:.0f},{e.z:.0f}) statt {want['extent']}")
mi = unreal.load_asset(WOOD_MI) if eal.does_asset_exist(WOOD_MI) else None
if mi is None:
    err(f"Material {WOOD_MI} fehlt")
else:
    par = mi.get_editor_property("parent")
    if not par or par.get_path_name().split(".")[0] != WOOD_PARENT:
        err(f"{WOOD_MI.split('/')[-1]}: Elternmaterial {par.get_name() if par else None} statt MI_Wood_Brown")
    pm = mi.get_editor_property("phys_material")
    if not pm or pm.get_name() != "PM_Wood":
        err(f"{WOOD_MI.split('/')[-1]}: Physik-Material {pm.get_name() if pm else None} statt PM_Wood")
for row, p in PLAN.items():
    if not p.get("copy_from"):
        continue
    if not eal.does_asset_exist(p["mesh"]):
        err(f"{row}: Mesh-Kopie {p['mesh']} fehlt"); continue
    m = unreal.load_asset(p["mesh"])
    mats = [x.material_interface.get_path_name().split(".")[0] if x.material_interface else None for x in m.get_editor_property("static_materials")]
    if any(x != p["material"] for x in mats):
        err(f"{row}: Kopie hat Material {mats} statt {p['material'].split('/')[-1]}")
# Durchsicht 07.10. (Befund 3): ein vorplatziertes Objekt der ESRPG-Elternklasse (z. B. die Werkbank der Testkarte) bekommt
# über die Tabelle das neue Modell, behält aber Kollision, Stützpunkte, Flamme und Skelett-Werkzeuge der Elternklasse ->
# auf der geladenen Karte darf kein Actor der Elternklasse mit einem Plan-Handle mehr stehen (Tools/swap_placed_buildings.py)
eas_ = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
parents = {unreal.load_asset(p["parent"]).generated_class(): (row, p["cls"].split("/")[-1]) for row, p in PLAN.items() if p["cls"] and p.get("new") is not None}
stale = []
for a in eas_.get_all_level_actors():
    hit = parents.get(a.get_class())
    if not hit:
        continue
    h = a.get_editor_property("BuildingObjectHandle")
    if h and str(h.row_name) == hit[0]:
        stale.append(f"{a.get_actor_label()} ({a.get_class().get_name()} -> {hit[1]})")
if stale:
    err(f"vorplatzierte Bauobjekte noch in der Elternklasse: {stale} – Tools/swap_placed_buildings.py")
print(f"{TAG} Tabelle, Kollisionen und Holz-Kopien: {len(errs)} Fehler")
st = {"t": 0.0, "i": 0, "actors": []}


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()


def comp(a, name, cls=unreal.ActorComponent):
    return next((c for c in a.get_components_by_class(cls) if c.get_name() == name), None)


def spawn_all():
    # Python kann im Play nichts verzögert spawnen (Handle muss vor BeginPlay stehen) -> Actors vor dem Play in die
    # Editor-Welt setzen (wie Tools/place_camp_fire.py), Play kopiert sie; danach nimmt Rückgängig sie samt Markierung „ungespeichert“ der Karte zurück
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in [a for a in eas.get_all_level_actors() if "AshPruefBau" in [str(t) for t in a.tags]]:
        eas.destroy_actor(a)   # Reste eines abgebrochenen Laufs
    for i, (row, p) in enumerate(PLAN.items()):
        cls = unreal.load_asset(p["cls"]).generated_class() if p["cls"] else unreal.load_asset(rows[row]["Class"].split("'")[1].rsplit(".", 1)[0]).generated_class()
        a = eas.spawn_actor_from_class(cls, unreal.Vector(2400.0 + 350.0 * i, 1800.0, 100.0), unreal.Rotator(0, 0, 0))
        a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=dt, row_name=row))
        a.set_editor_property("Built", True)
        a.set_actor_label(f"Pruef_{row}")
        a.tags = [unreal.Name("AshPruefBau"), unreal.Name(f"AshPruef_{row}")]
        st["actors"].append((row, a))
        if row in FREE:   # Vorschau (Built = False) auf dem Boden: ESRPG-Setzprüfung CheckBuildStatus muss „darf bauen“ sagen
            s = unreal.Vector(2400.0 + 350.0 * i, 3500.0, 200.0)   # Bau-Raum des Testgeländes, neben der Rampe
            hit = unreal.SystemLibrary.line_trace_single(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
                                                         s, s - unreal.Vector(0, 0, 700), unreal.TraceTypeQuery.ECC_VISIBILITY, False, [],
                                                         unreal.DrawDebugTrace.NONE, True).to_tuple()
            if not hit[0]:
                err(f"{row}: kein Boden unter dem Vorschau-Platz {s}"); continue
            b = eas.spawn_actor_from_class(cls, hit[4], unreal.Rotator(0, 0, 0))   # auf Bodenhöhe, damit die Stützprüfung überlappt
            b.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=dt, row_name=row))
            b.set_editor_property("Built", False)
            b.set_actor_label(f"PruefVorschau_{row}")
            b.tags = [unreal.Name("AshPruefBau"), unreal.Name(f"AshPruefVorschau_{row}")]
            st["actors"].append((row + "#vorschau", b))
    print(f"{TAG} {len(st['actors'])} Bauobjekte in die Editor-Welt gesetzt")


def cleanup():
    if st["actors"]:
        unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
    st["actors"] = []


def near(a, b, tol=0.6):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


FREE = ("Building_Campfire", "Building_Workbench", "Building_Chest", "Building_Totem", "Building_Bed", "Building_Decoration_Standing_Torch")


def verify_all():
    w = worlds()[0]
    # S7even 07.10.: „Bauteile kann ich nicht setzen“ – Vorschau-Actors auf dem Boden fragen ESRPGs Gesamtprüfung
    for row, _ in st["actors"]:
        if not row.endswith("#vorschau"):
            continue
        base = row[:-len("#vorschau")]
        found = unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name(f"AshPruefVorschau_{base}"))
        if not found:
            err(f"{base}: Vorschau-Actor fehlt im Play"); continue
        # CheckBuildStatus(TargetActor) erwartet den vom Bautrace getroffenen Actor (Boden/Landschaft) -> Bodentrace unter der Vorschau
        a = found[0]
        loc = a.get_actor_location()
        hit = unreal.SystemLibrary.line_trace_single(w, loc + unreal.Vector(0, 0, 200), loc - unreal.Vector(0, 0, 500),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, False, [a], unreal.DrawDebugTrace.NONE, True).to_tuple()
        target = hit[9] if hit[0] else None
        if target is None:
            err(f"{base}: kein Boden unter der Vorschau bei {loc}"); continue
        ok = a.call_method("CheckBuildStatus", args=(target,))
        parts = {}
        for fn in ("CheckBuildCollisions", "CheckActorCollisions", "CheckSupport", "CheckClaim", "CheckOwnership"):
            try:
                parts[fn] = a.call_method(fn, args=(target,))
            except Exception:
                try:
                    parts[fn] = a.call_method(fn)
                except Exception as e:
                    parts[fn] = f"? ({str(e)[:40]})"
        want = bool(a.get_editor_property("PlacedOnLandscape"))   # Bett: nur auf gebautem Boden (ESRPG-Vorgabe, geerbt) -> auf Landschaft „nein“ erwartet
        print(f"{TAG} {base}: ESRPG-Setzprüfung auf {target.get_actor_label()} {ok} (erwartet {want}) – {parts}")
        if ok != want:
            err(f"{base}: ESRPG sagt „darf {'nicht ' if not ok else ''}bauen“, erwartet {want} – {parts}")
            for c in a.get_components_by_class(unreal.PrimitiveComponent):   # Stützpunkte: wo sitzen sie, was überlappen sie?
                if "SupportChecker" in [str(t) for t in c.component_tags]:   # V5-Tag (V4-Doku nennt CheckSupport)
                    l = c.get_world_location()
                    print(f"{TAG}   {c.get_name()} bei z={l.z:.0f} Profil {c.get_collision_profile_name()} überlappt "
                          f"{[o.get_actor_label() for o in c.get_overlapping_actors()]}")
    for row, _ in st["actors"]:
        if row.endswith("#vorschau"):
            continue
        p = PLAN[row]
        found = unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name(f"AshPruef_{row}"))
        if not found:
            err(f"{row}: Prüf-Actor fehlt im Play"); continue
        a = found[0]
        sm = comp(a, "StaticMesh", unreal.StaticMeshComponent)
        mesh = sm.static_mesh.get_path_name() if sm and sm.static_mesh else None
        grows = row.startswith("Building_Farming_Plant_")
        if row in STATIONS:   # Modell ist Handarbeit im BP: nur kein ESRPG-Modell und vorhanden
            if not mesh or "/EasySurvivalRPG/" in mesh:
                err(f"{row}: im Play Modell {mesh}")
        elif grows:   # Feldpflanzen wachsen (Farming 28.10.): beliebige Stufe derselben Pflanze, Größe schwankt
            art = p["mesh"].split("/")[-1].rsplit("_", 1)[0] + "_"
            if not mesh or not mesh.split(".")[-1].startswith(art):
                err(f"{row}: im Play Modell {mesh} statt Stufe von {art}")
        elif row.endswith("Feeder"):   # leer oder voll, den Wechsel macht der BP (FoodMesh)
            if not mesh or mesh.split(".")[-1] not in (p["mesh"].split("/")[-1], p["mesh"].split("/")[-1].replace("_Empty", "_Full")):
                err(f"{row}: im Play Modell {mesh} statt {p['mesh'].split('/')[-1]} oder voll")
        elif mesh != p["mesh"] + "." + p["mesh"].split("/")[-1]:
            err(f"{row}: im Play Modell {mesh} statt {p['mesh'].split('/')[-1]}")
        # S7even 07.10. morgens: Werkbank im Spiel unsichtbar – ESRPG versteckt nach dem Bauen das Standmodell und zeigt das
        # (bei uns leere) Skelett; das Standmodell muss im Play sichtbar sein
        if sm and (sm.hidden_in_game or not sm.is_visible()):
            err(f"{row}: Standmodell im Play versteckt (hidden_in_game {sm.hidden_in_game}, visible {sm.is_visible()})")
        if sm and row not in STATIONS and not grows and not near((sm.relative_scale3d.x, sm.relative_scale3d.y, sm.relative_scale3d.z), p["scale"], 0.01):
            err(f"{row}: Modell-Scale ({sm.relative_scale3d.x:.2f},{sm.relative_scale3d.y:.2f},{sm.relative_scale3d.z:.2f}) statt {p['scale']}")
        for cname, want in p["comps"].items():
            if "extent" in want:
                continue   # Baukollision: ESRPG entfernt sie am fertigen Objekt, geprüft ohne Play
            c = comp(a, cname, unreal.SceneComponent)
            if c is None:
                err(f"{row}: Bauteil {cname} fehlt"); continue
            if "skeletal" in want:
                if c.get_editor_property("skeletal_mesh_asset") is not None:
                    err(f"{row}: {cname} hat noch ein Skelett-Mesh")
                continue
            rl = c.relative_location
            if not near((rl.x, rl.y, rl.z), want["rel"]):
                err(f"{row}: {cname} bei ({rl.x:.0f},{rl.y:.0f},{rl.z:.0f}) statt {want['rel']}")
        print(f"{TAG} {row}: Modell {mesh.split('.')[-1] if mesh else None}, {len(p['comps'])} Bauteile geprüft")


STEPS = [(6.0, verify_all), (6.5, None)]


def tick(dt_):
    st["t"] += dt_
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt_)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt_)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cleanup()
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if errs:
    print(f"{TAG} FAILED ({len(errs)} Fehler, ohne Play)")
else:
    with unreal.ScopedEditorTransaction("AshPruefung"):
        spawn_all()
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
