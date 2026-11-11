# Kontrollbilder (nur ansehen, prüft nichts): Herstellen von Hand, an der Werkbank und am Lagerfeuer im Play auf L_AshTests
# (1 Spieler, Einstellung danach zurück). Bilder: Ash/Saved/Screenshots/WindowsEditor/ (Konsole „shot showui“).
# Aufruf: Tools/run_check.sh Tools/shot_herstellen.py ASH-SHOTC   (Editor offen, kein Play)
import json
import unreal

TAG = "ASH-SHOTC"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
CRAFT_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent").generated_class()
CC_CLS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
PROF_CLS = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class()
st = {"t": 0.0, "step": 0}


def w():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(w(), 0)


def hud():
    return pc().get_hud().get_editor_property("HUD")


def shot(name):
    def f():
        unreal.SystemLibrary.execute_console_command(w(), "shot showui")
        print(f"{TAG} Bild {name}")
    return f


def hand():
    hud().call_method("AshOpenWindow", ("Inventar",))


def hand_craft():
    hud().call_method("WindowAction", ("Craft",))


def close():
    hud().call_method("AshOpenWindow", ("Zu",))


def station(word):
    def f():
        found = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w(), unreal.Actor)
                 if word in a.get_class().get_name() and a.get_component_by_class(CRAFT_CLS) and a.get_component_by_class(CC_CLS)]
        if not found:
            print(f"{TAG} keine Station {word}")
            return
        pc().get_controlled_pawn().get_component_by_class(PROF_CLS).call_method("DebugQueueOpenBench", (found[0],))
    return f


STEPS = [(5.0, hand), (6.0, shot("inventar")), (6.5, hand_craft), (7.5, shot("hand")), (8.0, close), (9.0, station("Workbench")), (11.0, shot("werkbank")),
         (11.5, close), (12.5, station("Campfire")), (14.5, shot("lagerfeuer")), (15.0, close), (16.0, None)]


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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
