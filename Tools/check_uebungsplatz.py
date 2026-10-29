# Prüfung Übungsplatz (Tools/place_uebungsplatz.py, Handtest 04.10.: Block/Parieren/Treffer-Reaktion allein testen):
# Play auf L_AshTests_V2, Spieler 3 m vor dem Übungs-Angreifer -> er greift an (Ziel = Spieler) und trifft in 8 s mindestens
# einmal, je Treffer höchstens 8 Schaden (Schwert 18 + Grundschaden -14, ESRPG-Streuung ±20 %), hat 5000 Leben.
# Aufruf: Tools/run_check.sh Tools/check_uebungsplatz.py ASH-UEBUNGCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-UEBUNGCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "errs": [], "drops": [], "hp": None}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def w():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda x: unreal.GameplayStatics.get_game_mode(x) is None)[0]


def host():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(w(), PC) if p.is_locally_controlled()][0]


def trainer():
    return unreal.GameplayStatics.get_all_actors_with_tag(w(), "AshUebung")[0]


def s_start():
    t, h = trainer(), host()
    h.call_method("ChangeHealth", (1000.0, False, None))
    loc = t.get_actor_location() + t.get_actor_forward_vector() * 300.0
    h.set_actor_location(loc, False, False)
    st["hp"] = h.get_editor_property("Health")


def watch():
    if st["hp"] is None or st.get("done"):
        return
    hp = host().get_editor_property("Health")
    if hp < st["hp"] - 0.5:
        st["drops"].append(round(st["hp"] - hp, 1))
    st["hp"] = hp


def s_check():
    st["done"] = True
    t = trainer()
    tgt = t.get_editor_property("TargetActor")
    print(f"{TAG} Übungs-Angreifer: Ziel {tgt.get_name() if tgt else None}, Treffer {st['drops']}, Leben {t.get_editor_property('MaxHealth'):.0f}")
    if tgt != host():
        err("Übungs-Angreifer greift den Spieler nicht an")
    if not st["drops"]:
        err("Übungs-Angreifer trifft in 8 s nicht")
    elif max(st["drops"]) > 8.0:
        err(f"Übungs-Angreifer trifft zu hart ({max(st['drops'])}, erwartet höchstens 8)")
    if abs(t.get_editor_property("MaxHealth") - 5000.0) > 0.5:
        err(f"Übungs-Angreifer hat {t.get_editor_property('MaxHealth'):.0f} Leben, erwartet 5000")


STEPS = [(4.0, s_start), (12.0, s_check), (12.5, None)]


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
    if les.is_in_play_in_editor() and st["t"] > 4.0:
        try:
            watch()
        except Exception as e:
            err(f"Messung: {e}")
            st["done"] = True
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
        err(f"Ausnahme in {fn.__name__ if fn else 'Ende'}: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
