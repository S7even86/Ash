# Bilder (mit Anzeigen, Saved/Screenshots/WindowsEditor/ScreenShot*.png) vom Schlaf-Übergang (02.10.2026, Tools/add_sleep_fade.mjs): Play auf L_AshTests, 22 Uhr, alle Figuren legen sich
# hin (ToggleSleep), dann Fotos 0,5 / 1,5 / 3 / 4,5 / 6 s danach und die Uhr. Speichert nichts.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_sleep_fade.py   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
fat_cls = unreal.load_asset("/Game/Ash/Systems/Survival/AC_AshFatigue").generated_class()
st = {"t": 0.0, "i": 0, "start": None}


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def shot(tag):
    def f():
        w = worlds()[0]
        m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
        fade_cls = unreal.load_asset("/Game/Ash/UI/WBP_AshSleepFade").generated_class()
        ws = [x for x in unreal.ObjectIterator(fade_cls) if x.get_world() == w and not x.get_name().startswith("Default__")]
        print(f"ASH-DIAGSLEEP {tag}: Uhr {m.get_editor_property('TimeOfDay'):.2f} Tag {m.get_editor_property('DayCount')} | "
              f"Abblende {len(ws)} Deckkraft {[round(x.get_render_opacity(), 2) for x in ws]} im Bild {[x.is_in_viewport() for x in ws]}")
        unreal.SystemLibrary.execute_console_command(w, "shot showui")   # HighResShot zeigt keine Anzeigen (UMG)
    return f


def sleep_all():
    w = worlds()[0]
    for c in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
        c.get_component_by_class(fat_cls).call_method("ToggleSleep", (None, 1.0))


STEPS = [(12.0, lambda: unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * SetTimeOfDay 22")),
         (16.0, sleep_all), (16.5, shot("0,5 s")), (17.5, shot("1,5 s")), (19.0, shot("3 s")), (20.5, shot("4,5 s")),
         (22.0, shot("6 s")), (23.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGSLEEP fertig")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        print("ASH-DIAGSLEEP Fehler", e)
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DIAGSLEEP: Play läuft")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGSLEEP gestartet")
