# Prüfung Truhen und Kleiderpuppe (Kapitel 16, 31.10.): Rückgabe beim Zerstören, im Play über BP_BuildingComponent.TryDestruct wie das Hammer-Menü. Danach ist das Teil weg und im Inventar liegen die Herstellkosten.
# Dazu ohne Play: Rezept ergibt den Bau-Gegenstand, der setzt die Bauzeile, die Bauzeile hat die richtige Klasse. Muster: Tools/check_build_refund.py.
# Aufruf: Tools/run_check.sh Tools/check_truhen_bauen.py ASH-TRUHENBAU   (Editor offen, kein Play, Karte L_AshTests_V2)
import unreal

TAG = "ASH-TRUHENBAU"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte erst {MAP} laden")
DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
I = "/Game/Ash/Items/"
# (Zeile, Klassenpfad, erwartete Rückgabe, Rezept, Gegenstand)
VOLL = [("Building_Chest", I + "BP_AshChest", {"Ash_Stick": 12, "Ash_Straw": 10, "Component_Fiber": 6}, "Character_Chest", "Building_Chest"),
        ("Ash_ChestMedium", I + "BP_AshChestMedium", {"Component_Plank": 20, "Component_Fiber": 4}, "Ash_Recipe_ChestMedium", "Ash_Build_ChestMedium"),
        ("Building_StorageChest", I + "BP_AshStorageChest", {"Ash_Wood_Oak": 25, "Component_IronIngot": 6}, "Workbench_StorageChest", "Building_StorageChest"),
        ("Building_Mannequin", I + "BP_AshMannequin", {"Component_Wood": 18, "Component_IronIngot": 4}, "Building_Mannequin", "Building_Mannequin")]
CASES = [v[:3] for v in VOLL]
ROHSTOFFE = sorted({k for _r, _c, w in CASES for k in w})
errs, st = [], {"t": 0.0, "i": 0, "actors": []}


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def server_pc():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return ws[0], unreal.GameplayStatics.get_player_controller(ws[0], 0)


def count():
    _w, pc = server_pc()
    items = pc.call_method("GetInventoryContainer_BPI").call_method("GetItemList")
    return {n: sum(int(v) for k, v in (items or {}).items() if str(k) == n) for n in ROHSTOFFE}


def spawn():
    for a in [a for a in eas.get_all_level_actors() if "AshPruefRefund" in [str(t) for t in a.tags]]:
        eas.destroy_actor(a)
    for i, (row, cls, _w) in enumerate(CASES):
        c = unreal.load_asset(cls).generated_class()
        a = eas.spawn_actor_from_class(c, unreal.Vector(-600.0 - 500.0 * i, -1600.0, 2000.0), unreal.Rotator(0, 0, 0))
        a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DT, row_name=row))
        a.set_editor_property("Built", True)
        a.tags = [unreal.Name("AshPruefRefund"), unreal.Name(f"AshPruefRefund_{i}")]
        st["actors"].append(a)


def cleanup():
    if st["actors"]:   # Rückgängig nimmt die Prüfobjekte samt Markierung „ungespeichert“ der Karte zurück
        unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")


def destruct(i):
    w, pc = server_pc()
    found = unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name(f"AshPruefRefund_{i}"))
    if not found:
        err(f"{CASES[i][0]}: Prüf-Objekt fehlt im Play"); return
    bc = pc.get_components_by_class(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class())[0]
    st["before"] = count()
    st["ok"] = bc.call_method("TryDestruct", (found[0],))
    st["case"] = i


def verify():
    w, _pc = server_pc()
    row, _c, want = CASES[st["case"]]
    gone = not unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name(f"AshPruefRefund_{st['case']}"))
    now = count()
    got = {n: now[n] - st["before"][n] for n in now if now[n] - st["before"][n]}
    print(f"{TAG} {row}: TryDestruct {st['ok']}, weg {gone}, zurück {got} (erwartet {want})")
    if not gone:
        err(f"{row}: nach dem Zerstören noch da")
    if got != want:
        err(f"{row}: zurück {got} statt {want}")


STEPS = [x for i in range(len(CASES)) for x in ((4.0 + 1.5 * i, lambda i=i: destruct(i)), (5.0 + 1.5 * i, verify))] + [(4.5 + 1.5 * len(CASES), None)]


def tick(dt_):
    st["t"] += dt_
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


L = unreal.DataTableFunctionLibrary
def spalte(tab, sp):
    d = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/" + tab)
    return dict(zip([str(n) for n in L.get_data_table_row_names(d)], L.get_data_table_column_as_string(d, sp)))
erg, klassen, griffe, namen = spalte("DT_Blueprints", "ResultItems"), spalte("DT_BuildingObjects", "Class"), spalte("DT_Items", "Handles"), spalte("DT_Items", "Name")
for zeile, kl, _w, rezept, gegenstand in VOLL:
    if gegenstand not in erg.get(rezept, ""):
        err(f"{rezept}: ergibt nicht {gegenstand}")
    if zeile not in griffe.get(gegenstand, ""):
        err(f"{gegenstand}: setzt nicht {zeile}")
    if kl.split("/")[-1] not in klassen.get(zeile, ""):
        err(f"{zeile}: Klasse {klassen.get(zeile)}")
    print(f"{TAG} {gegenstand}: Name {namen.get(gegenstand, '')[-22:]}")
with unreal.ScopedEditorTransaction("AshPruefung"):
    spawn()
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
