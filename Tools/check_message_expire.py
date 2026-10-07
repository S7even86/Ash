# Prüfung „Meldungen bleiben nicht stehen“ (Tools/add_message_expire.mjs): im Play beim Host die ESRPG-Bildschirmanzeige
# ausblenden (wie bei offenem Werkbank-Fenster), drei Meldungen hinzufügen, wieder einblenden: nach 7 s sind alle weg.
# Ohne den Zeitgeber blieben sie stehen (gemessen 07.10.: 11 Meldungen, Animation lief nicht).
# Aufruf: Tools/run_check.sh Tools/check_message_expire.py ASH-MSGEXPIRECHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-MSGEXPIRECHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
HUD_C = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_HUD").generated_class()
errs, st = [], {"t": 0.0, "i": 0}


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def hud():
    w = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]
    found = list(unreal.WidgetLibrary.get_all_widgets_of_class(w, HUD_C, False))
    if not found:
        raise RuntimeError("kein UI_HUD beim Host")
    return found[0]


def add():
    h = hud()
    h.set_visibility(unreal.SlateVisibility.COLLAPSED)
    for n in range(3):
        h.call_method("AddEventMessage", (unreal.Text(f"Prüfmeldung {n}"), unreal.LinearColor(1, 0.8, 0.2, 1)))
    st["n0"] = len(h.get_editor_property("EventMessages"))


def show():
    hud().set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)


def verify():
    n = len(hud().get_editor_property("EventMessages"))
    print(f"{TAG} Meldungen: nach dem Hinzufügen {st['n0']}, 7 s später {n} (erwartet 0)")
    if st["n0"] < 3:
        err(f"nur {st['n0']} Meldungen angekommen")
    if n:
        err(f"{n} Meldungen stehen noch")


STEPS = [(4.0, add), (5.0, show), (12.0, verify), (12.5, None)]


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
