# Prüfung „Zerstören gibt Rohstoffe zurück“ (Tools/add_build_refund.mjs): im Play (Testkarte) zerstört der Host über
# BP_BuildingComponent.TryDestruct (wie das Hammer-Menü auf dem Server) ein Holzfundament und eine Holzwand:
# danach sind beide weg und im Inventar liegen 8 bzw. 4 Holz mehr; ein Steinfundament gibt 8 Stein und 4 Holz (Kosten nach ARK, S7even 07.10.).
# Aufruf: Tools/run_check.sh Tools/check_build_refund.py ASH-BUILDREFUNDCHECK   (Editor offen, kein Play, Karte L_AshTests)
import unreal

TAG = "ASH-BUILDREFUNDCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte erst {MAP} laden")
DT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
BO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/"
# (Zeile, Klasse, erwartete Rückgabe)
CASES = [("Building_Modular_Foundation", "BP_Building_Foundation", {"Component_Wood": 8, "Component_Stone": 0}),
         ("Building_Modular_Wall", "BP_Building_Wall", {"Component_Wood": 4, "Component_Stone": 0}),
         ("Building_Modular_Stone_Foundation", "BP_Building_Foundation", {"Component_Wood": 4, "Component_Stone": 8})]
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
    return {n: sum(int(v) for k, v in (items or {}).items() if str(k) == n) for n in ("Component_Wood", "Component_Stone")}


def spawn():
    for a in [a for a in eas.get_all_level_actors() if "AshPruefRefund" in [str(t) for t in a.tags]]:
        eas.destroy_actor(a)
    for i, (row, cls, _w) in enumerate(CASES):
        c = unreal.load_asset(BO + cls).generated_class()
        a = eas.spawn_actor_from_class(c, unreal.Vector(-600.0 - 500.0 * i, -1600.0, 2000.0), unreal.Rotator(0, 0, 0))
        a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=DT, row_name=row))
        a.set_editor_property("Built", True)
        a.tags = [unreal.Name("AshPruefRefund"), unreal.Name(f"AshPruefRefund_{i}")]
        st["actors"].append(a)


def cleanup():
    for a in st["actors"]:
        try:
            eas.destroy_actor(a)
        except Exception:
            pass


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
    got = {n: now[n] - st["before"][n] for n in now}
    print(f"{TAG} {row}: TryDestruct {st['ok']}, weg {gone}, zurück {got} (erwartet {want})")
    if not gone:
        err(f"{row}: nach dem Zerstören noch da")
    if got != want:
        err(f"{row}: zurück {got} statt {want}")


STEPS = [(4.0, lambda: destruct(0)), (5.0, verify), (5.5, lambda: destruct(1)), (6.5, verify),
         (7.0, lambda: destruct(2)), (8.0, verify), (8.5, None)]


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


spawn()
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
