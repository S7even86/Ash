# Prüfung Abnahme fz12 (09.10.): zweimal sterben -> beide Male erscheint der Ash-Todesbildschirm „GEFALLEN“ (WBP_AshDeathScreen
# im Viewport, Titel sichtbar), nach 13 s wacht die Figur von selbst auf. ESRPG legt beim zweiten Tod dasselbe Todesmenü wieder in
# den Viewport (BP_HUD_Game.CreateDeathMenu); vorher fehlte der Bildschirm dann.
# Aufruf: Tools/run_check.sh Tools/check_tod_zweimal.py ASH-TOD2   (Editor offen, kein Play; L_AshTests_V2)
import unreal

TAG = "ASH-TOD2"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
SCREEN = unreal.load_asset("/Game/Ash/UI/Windows/WBP_AshDeathScreen").generated_class()
st = {"t": 0.0, "step": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def kill():
    p = pawn()
    st["dead"] = p
    p.call_method("ChangeHealth", (-100000.0, False, None))


def screen_shown(label):
    def f():
        w = world()
        shown = []
        for wd in unreal.ObjectIterator(unreal.UserWidget):
            try:
                if wd.get_world() == w and wd.get_class() == SCREEN and wd.is_visible():
                    title = wd.get_editor_property("Title")
                    shown.append(round(title.get_render_opacity(), 2) if title else None)
            except Exception:
                pass
        print(f"{TAG} {label}: Todesbildschirme sichtbar {shown}")
        menu_cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_DeathMenu").generated_class()
        for wd in unreal.ObjectIterator(unreal.UserWidget):
            try:
                if wd.get_world() != w:
                    continue
                c = wd.get_class()
                if c == SCREEN or unreal.MathLibrary.class_is_child_of(c, menu_cls):
                    par = wd.get_parent()
                    print(f"{TAG}   {wd.get_name()} im Viewport {wd.is_in_viewport()} sichtbar {wd.is_visible()} Eltern {par.get_name() if par else None}")
            except Exception:
                pass
        if not shown or max(x or 0 for x in shown) < 0.9:
            err(f"{label}: kein sichtbarer Todesbildschirm mit Titel „GEFALLEN“")
    return f


def woke(label):
    def f():
        p = pawn()
        alive = p is not None and p != st.get("dead")
        print(f"{TAG} {label}: neue Figur {p.get_name() if p else None}")
        if not alive:
            err(f"{label}: Figur nicht wieder aufgewacht")
    return f


STEPS = [(10.0, kill), (12.0, screen_shown("erster Tod")), (25.0, woke("nach dem ersten Tod")),
         (27.0, kill), (29.0, screen_shown("zweiter Tod")), (42.0, woke("nach dem zweiten Tod")), (43.0, None)]


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["step"]]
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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
