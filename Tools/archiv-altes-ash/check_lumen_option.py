# Prüfung Grafik-Einstellung „Lumen“ (02.10.2026, Tools/add_lumen_option.mjs): Play auf L_AshTests_V2.
# Aufruf: Tools/run_check.sh Tools/check_lumen_option.py ASH-LUMENCHECK   (Editor offen, kein Play)
# Geprüft:
#   - Im ESRPG-Grafikmenü (UI_GraphicSettings, im Pausenmenü über BP_HUD_Game.OpenPauseMenu) steckt die Zeile
#     WBP_AshLumenOption und zeigt die gemerkte Einstellung.
#   - BFL_AshSettings.SetLumenOn(aus): r.Lumen.DiffuseIndirect.Allow und r.Lumen.Reflections.Allow = 0, Spielstand
#     „AshSettings“ merkt LumenOff; das Menü zeigt „Aus“. SetLumenOn(an): beide 1, Menü zeigt „An“.
#   - Neustart von Play mit gemerktem „aus“: BP_AshGameState setzt Lumen beim Start wieder aus.
# Am Ende ist Lumen wieder an (auch im Spielstand), wie vor der Prüfung.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
TAG = "ASH-LUMENCHECK"
SLOT = "AshSettings"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)


def cls(path):
    a = unreal.load_asset(path)
    return a.generated_class() if a else None


menu_cls = cls("/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_GraphicSettings")
opt_cls = cls("/Game/Ash/UI/WBP_AshLumenOption")
pause_cls = cls("/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_PauseMenu")
bfl_cls = cls("/Game/Ash/Core/BFL_AshSettings")
st = {"t": 0.0, "step": 0, "errs": [], "pie": 0}


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def world():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def cvars():
    w = world()
    return (unreal.SystemLibrary.get_console_variable_int_value("r.Lumen.DiffuseIndirect.Allow"),
            unreal.SystemLibrary.get_console_variable_int_value("r.Lumen.Reflections.Allow"))


def set_lumen(on):
    # Der versteckte Welt-Parameter der Blueprint-Bibliothek steht je nach Kompilier-Stand vorn oder hinten
    # (03.10.: nach Neu-Kompilieren hinten) – beide Reihenfolgen versuchen.
    cdo = unreal.get_default_object(bfl_cls)
    try:
        cdo.call_method("SetLumenOn", (world(), on))
    except TypeError:
        cdo.call_method("SetLumenOn", (on, world()))


def saved_off():
    s = unreal.GameplayStatics.load_game_from_slot(SLOT, 0)
    return None if s is None else s.get_editor_property("LumenOff")


def menu_shows():
    # wie Esc im Spiel: ESRPG-HUD öffnet das Pausenmenü (enthält UI_GraphicSettings), danach wieder zu
    w = world()
    hud = unreal.GameplayStatics.get_player_controller(w, 0).get_hud()
    hud.call_method("OpenPauseMenu")
    opts = [o for o in unreal.ObjectIterator(opt_cls) if o.get_world() == w and not o.get_name().startswith("Default__")
            and o.get_typed_outer(pause_cls) is not None and o.get_typed_outer(pause_cls).is_in_viewport()]
    shown = [o.get_editor_property("CbLumen").get_selected_option() for o in opts]
    hud.call_method("ClosePauseMenu")
    return shown


def expect(label, on):
    a = cvars()
    want = (1, 1) if on else (0, 0)
    if a != want:
        err(f"{label}: Lumen-Schalter {a}, erwartet {want}")
    if saved_off() != (not on):
        err(f"{label}: Spielstand bLumenOff {saved_off()}, erwartet {not on}")
    shown = menu_shows()
    want_txt = "An" if on else "Aus"
    if shown != [want_txt]:
        err(f"{label}: Menü zeigt {shown}, erwartet ['{want_txt}']")
    print(f"{TAG} {label}: Schalter {a}, gemerkt aus={saved_off()}, Menü {shown}")


def step_off():
    set_lumen(False)
    expect("aus", False)


def step_on():
    set_lumen(True)
    expect("an", True)


def step_restart_prep():
    set_lumen(False)
    unreal.SystemLibrary.execute_console_command(world(), "r.Lumen.DiffuseIndirect.Allow 1")
    unreal.SystemLibrary.execute_console_command(world(), "r.Lumen.Reflections.Allow 1")
    les.editor_request_end_play()


def step_after_restart():
    a = cvars()
    if a != (0, 0):
        err(f"Neustart mit gemerktem aus: Schalter {a}, erwartet (0, 0)")
    print(f"{TAG} Neustart mit gemerktem aus: Schalter {a}")
    set_lumen(True)
    expect("zurück an", True)


STEPS = [(10.0, step_off), (12.0, step_on), (14.0, step_restart_prep), ("restart", None),
         (12.0, step_after_restart), (14.0, None)]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")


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
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            finish()
        return
    t, fn = STEPS[st["step"]]
    if t == "restart":
        if not les.is_in_play_in_editor():
            st["step"] += 1
            st["t"] = 0.0
            les.editor_request_begin_play()
        return
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


missing = [n for n, c in (("UI_GraphicSettings", menu_cls), ("WBP_AshLumenOption", opt_cls), ("BFL_AshSettings", bfl_cls)) if c is None]
if missing:
    print(f"{TAG} FAILED (fehlt: {missing})")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
