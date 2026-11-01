# Prüfung im Play: Das Tor zur Test-Figur (BP_AshAnimTestTor) lädt L_AshTests_V2 neu, danach spielt man die Test-Figur.
# Aufruf: bash Tools/run_check.sh Tools/check_anim_tor.py ASH-ANIMTOR   (L_AshTests_V2 offen, kein Play)
import unreal

TAG = "ASH-ANIMTOR"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
st = {"t": 0.0, "i": 0, "fehler": []}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def figur():
    return unreal.GameplayStatics.get_player_pawn(welt(), 0)


def hinein():
    tor = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.Actor) if a.get_class().get_name() == "BP_AshAnimTestTor_C")
    print(TAG, "vorher", welt().get_name(), figur().get_class().get_name())
    figur().set_actor_location(tor.get_actor_location() + unreal.Vector(0.0, 0.0, 120.0), False, True)


def urteil():
    print(TAG, "nachher", welt().get_name(), figur().get_class().get_name())
    if not welt().get_name().endswith("L_AshTests_V2"):
        st["fehler"].append(f"Karte {welt().get_name()}, erwartet L_AshTests_V2")
    if figur().get_class().get_name() != "BP_AshAnimTestFigur_C":
        st["fehler"].append(f"Figur {figur().get_class().get_name()}, erwartet BP_AshAnimTestFigur_C")


STEPS = [(6.0, hinein), (18.0, urteil), (18.2, None)]


def takt(dt):
    try:
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                print(f"{TAG} FAILED {st['fehler']}" if st["fehler"] else f"{TAG} PASSED")
            return
        if not unreal.EditorLevelLibrary.get_pie_worlds(False):
            return
        st["t"] += dt
        t_, fn = STEPS[st["i"]]
        if st["t"] < t_:
            return
        st["i"] += 1
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        st["fehler"].append(str(e))
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(TAG, "gestartet")
