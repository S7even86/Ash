# Prüfung Testgelände-Tisch (BP_AshTestTisch, Tools/add_test_tisch.mjs). Play auf L_AshTests:
#   nach RespawnSeconds + 8 s liegen auf Ash_Test_Tisch_Beispiel alle Gegenstände (ESRPG BP_Item im Umkreis 250 cm, Unterkante auf der
#   Tischplatte), in jeder Play-Welt (Server
#   und Mitspieler); dann wird einer auf dem Server entfernt (wie Aufheben); nach RespawnSeconds + 2 s liegen wieder alle da.
# Aufruf: Tools/run_check.sh Tools/check_test_tisch.py ASH-TISCHCHECK   (Editor offen, L_AshTests, kein Play)
import unreal

TAG = "ASH-TISCHCHECK"
ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
errs = []
st = {"t": 0.0, "i": 0}


def err(t):
    errs.append(t); print(f"{TAG} FEHLER {t}")


ed = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Test_Tisch_Beispiel"), None)
if ed is None:
    raise RuntimeError(f"{TAG}: Ash_Test_Tisch_Beispiel fehlt (Tools/place_test_tisch.py)")
WANT = len(ed.get_editor_property("Items"))
WAIT = ed.get_editor_property("RespawnSeconds")
POS = ed.get_actor_location()
TOP = 81.6                                    # Tischplatte S_TableWooden


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def on_table(w):
    cls = unreal.load_asset(ITEM).generated_class()
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if (a.get_actor_location() - POS).length() < 250]


def count(label):
    for w in worlds():
        n = len(on_table(w))
        role = "Server" if unreal.GameplayStatics.get_game_mode(w) else "Mitspieler"
        print(f"{TAG} {label} {role}: {n} von {WANT} Gegenständen auf dem Tisch")
        if n != WANT:
            err(f"{label} {role}: {n} statt {WANT}")
        if label == "Start":                      # nach dem ersten Aufräumen: Unterkante auf der Tischplatte (81,6 cm)
            for a in on_table(w):
                o, e = a.get_actor_bounds(False)
                bottom = o.z - e.z - POS.z
                if abs(bottom - TOP) > 6:
                    err(f"{role} {a.get_editor_property('ItemHandle').row_name}: Unterkante {bottom:.1f} cm statt {TOP:.1f}")
            cls = unreal.load_asset(ITEM).generated_class()
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                p = a.get_actor_location()
                print(f"{TAG}   {role} {a.get_editor_property('ItemHandle').row_name} bei {p.x:.0f},{p.y:.0f},{p.z:.0f} "
                      f"Abstand {(p - POS).length():.0f}")


def take_one():
    items = on_table(worlds()[0])
    if not items:
        err("nichts zum Entfernen"); return
    items[0].destroy_actor()
    print(f"{TAG} einen Gegenstand auf dem Server entfernt")


STEPS = [(8.0 + WAIT, lambda: count("Start")), (8.5 + WAIT, take_one), (8.5 + 2 * WAIT + 3.0, lambda: count("Nachgelegt")),
         (9.0 + 2 * WAIT + 3.0, None)]   # Zeit läuft ab Play-Anforderung (Laden zählt mit)


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": OLD})))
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


import json
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
OLD = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2})))   # Mitspieler mitprüfen
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet ({WANT} Gegenstände, Nachlegen nach {WAIT:.0f} s)")
