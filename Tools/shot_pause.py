# Kontrollbilder (nur ansehen, prüft nichts): Pause → Speichern und Pause → Laden im Play auf L_AshTests (1 Spieler,
# Einstellung danach zurück). Bilder: Ash/Saved/Screenshots/WindowsEditor/ (Konsole „shot showui“, mit Oberfläche).
# Aufruf: Tools/run_check.sh Tools/shot_pause.py ASH-SHOT   (Editor offen, kein Play)
import json
import unreal

TAG = "ASH-SHOT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
st = {"t": 0.0, "step": 0}


def w():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def shot(name):
    def f():
        unreal.SystemLibrary.execute_console_command(w(), "shot showui")
        print(f"{TAG} Bild {name}")
    return f


def pause():
    unreal.GameplayStatics.get_player_controller(w(), 0).get_hud().call_method("OpenPauseMenu")


def choose(item):
    def f():
        unreal.GameplayStatics.get_player_controller(w(), 0).get_hud().get_editor_property("PauseMenu").call_method("MenuChosen", (item,))
    return f


STEPS = [(5.0, pause), (6.0, choose("Save")), (7.5, shot("pause_speichern")), (8.0, pause), (8.5, choose("Load")), (10.0, shot("pause_laden")), (11.0, None)]


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} PASSED (nur Bilder)")
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        print(f"{TAG} Ausnahme {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
