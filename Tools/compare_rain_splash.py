# Vergleichsfoto Regen-Spritzer (ws7, 07.10.): Play auf L_AshTests, Mittag, Regen, Blick schräg auf den Boden vor der Figur,
# nach 12 s ein Foto (Saved/Screenshots/WindowsEditor/ScreenShot*.png), Play beenden. Variante über die Umgebung von
# Tools/add_rain_splash.mjs (ASH_SPLASH_SCALE, ASH_SPLASH_LIFE) VOR dem Lauf einspielen; dieses Skript ändert nichts.
# Aufruf: Tools/run_check.sh Tools/compare_rain_splash.py ASH-SPLASHSHOT   (Editor offen, kein Play, L_AshTests)
import unreal

TAG = "ASH-SPLASHSHOT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
st = {"t": 0.0, "i": 0}


def world():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def cmd(text):
    return lambda: unreal.SystemLibrary.execute_console_command(world(), text)


def place():
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    pawn = pc.get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)   # freie Stelle auf dem Testboden
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-35.0, yaw=0.0))
    print(f"{TAG} Figur gestellt, Blick 35° nach unten")


def shot():
    unreal.SystemLibrary.execute_console_command(world(), "shot")
    print(f"{TAG} Foto")


STEPS = [(6.0, cmd("ke * SetTimeOfDay 12")), (6.5, cmd("ke * SetWeatherIndex 2")), (7.0, cmd("ke * SetRainStrength 1")), (8.0, place),
         (18.0, place), (19.0, shot), (20.5, cmd("ke * SetWeatherIndex 0")), (21.5, None)]


def tick(dt):
    st["t"] += dt
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} PASSED")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        print(f"{TAG} FEHLER {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
