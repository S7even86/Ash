# Bilder der Regen-Spritzer (02.10.2026, Tools/add_rain_splash.mjs): Play auf L_AshTests, Regen, Blick schräg auf den
# Boden, Fotos mittags und nachts (Saved/Screenshots/WindowsEditor/ScreenShot*.png). Zählt nebenbei die Partikel der
# Spritzer-Emitter nicht (Python kommt an die Zahl nicht heran) – Urteil über das Bild. Speichert nichts.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_rain_splash.py   (Editor offen, kein Play, Testkarte geladen)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}


def world():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def cmd(text):
    return lambda: unreal.SystemLibrary.execute_console_command(world(), text)


def look_down():
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    r = pc.get_control_rotation()
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-25.0, yaw=r.yaw))
    print("ASH-DIAGSPLASH Blick nach unten")


def shot(tag):
    def f():
        unreal.SystemLibrary.execute_console_command(world(), "shot")
        print("ASH-DIAGSPLASH Foto", tag)
    return f


DEBUG = ["fx.Niagara.Debug.Hud.Enabled 1", "fx.Niagara.Debug.Hud.SystemFilter NS_AshRain*", "fx.Niagara.Debug.Hud.SystemVerbosity 2",
         "fx.Niagara.Debug.Hud.SystemEmitterVerbosity 2"]


def debug_hud(on):
    def f():
        for c in (DEBUG if on else ["fx.Niagara.Debug.Hud.Enabled 0"]):
            unreal.SystemLibrary.execute_console_command(world(), c)
    return f


def shot_ui(tag):
    def f():
        unreal.SystemLibrary.execute_console_command(world(), "shot showui")
        print("ASH-DIAGSPLASH Foto", tag)
    return f


STEPS = [(8.0, cmd("ke * SetTimeOfDay 12")), (8.5, cmd("ke * SetWeatherIndex 2")), (9.0, look_down), (9.5, debug_hud(True)),
         (20.0, shot_ui("Zähler")), (21.0, debug_hud(False)), (22.0, look_down), (23.0, shot("Mittag Regen")), (24.0, cmd("ke * SetTimeOfDay 22")), (30.0, look_down),
         (31.0, shot("Nacht Regen")), (32.0, cmd("ke * SetWeatherIndex 0")), (33.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGSPLASH fertig")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        print("ASH-DIAGSPLASH Fehler", e)
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DIAGSPLASH: Play läuft")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGSPLASH gestartet")
