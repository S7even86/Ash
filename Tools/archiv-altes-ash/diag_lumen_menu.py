# Bild vom ESRPG-Grafikmenü mit der Zeile „Lumen-Beleuchtung“ (02.10.2026, Tools/add_lumen_option.mjs): Play auf der
# geladenen Karte, Pausenmenü öffnen, Seite „Grafik“ zeigen, Foto mit Anzeigen (Saved/Screenshots/WindowsEditor/ScreenShot*.png).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_lumen_menu.py   (Editor offen, kein Play). Speichert nichts.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
pause_cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_PauseMenu").generated_class()
st = {"t": 0.0, "i": 0}


def world():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def open_graphics():
    w = world()
    unreal.GameplayStatics.get_player_controller(w, 0).get_hud().call_method("OpenPauseMenu")
    gfx_cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_GraphicSettings").generated_class()
    g = [x for x in unreal.ObjectIterator(gfx_cls) if x.get_world() == w and x.get_typed_outer(pause_cls) is not None
         and x.get_typed_outer(pause_cls).is_in_viewport()][0]
    m = g.get_typed_outer(pause_cls)   # wie Klick auf „Settings“, dann „Graphic settings“
    m.get_editor_property("MenuWidgetSwitcher").set_active_widget_index(1)
    m.play_animation(m.get_editor_property("ShowSettings"))
    m.get_editor_property("AudioSettings").set_visibility(unreal.SlateVisibility.HIDDEN)
    g.set_visibility(unreal.SlateVisibility.VISIBLE)
    print("ASH-DIAGLUMENMENU Grafik-Seite offen")


def shot():
    unreal.SystemLibrary.execute_console_command(world(), "shot showui")
    print("ASH-DIAGLUMENMENU Foto")


STEPS = [(8.0, open_graphics), (10.0, shot), (12.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGLUMENMENU fertig")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        print("ASH-DIAGLUMENMENU Fehler", e)
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DIAGLUMENMENU: Play läuft")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGLUMENMENU gestartet")
