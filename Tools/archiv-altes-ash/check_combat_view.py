# Prüfung Handtest 04.10. i1 („in der Ich-Sicht sieht man in Oberkörper/Hände, Zielen im Nahkampf schwer“ -> laut Testpunkt:
# im Kampf automatisch Schulter-Sicht). Play auf L_AshTests_V2:
#   - eigene Figur in die Ich-Sicht (SetFirstPerson ohne Speichern), dann blocken (ESRPG SetBlockingMode true) -> nach
#     kurzer Zeit Schulter-Sicht (FirstPerson aus, CombatAuto an); die gemerkte Wahl bleibt unberührt
#   - Block aus -> nach CombatHoldSeconds (+ Spielraum) wieder Ich-Sicht (CombatAuto aus)
#   - in der Schulter-Sicht ändert Blocken nichts (kein Wechsel in die Ich-Sicht danach)
# Aufruf: Tools/run_check.sh Tools/check_combat_view.py ASH-CVIEWCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-CVIEWCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def me():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)
    w = sorted(w, key=lambda x: unreal.GameplayStatics.get_game_mode(x) is None)[0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    ch = pc.get_controlled_pawn()
    ac = [c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshCameraMode"][0]
    return ch, ac


def state(label):
    ch, ac = me()
    fp, auto = ac.get_editor_property("bFirstPerson"), ac.get_editor_property("CombatAuto")
    print(f"{TAG} {label}: Ich-Sicht {fp}, automatisch {auto}, blockt {ch.get_editor_property('ShouldBlocking')}")
    return fp, auto


def s_fp():
    ch, ac = me()
    st["orig"] = ac.get_editor_property("bFirstPerson")
    ac.call_method("SetFirstPerson", (True, False))


def s_block_on():
    me()[0].call_method("SetBlockingMode", (True,))


def s_check_combat():
    fp, auto = state("blockt in der Ich-Sicht")
    if fp or not auto:
        err("Blocken in der Ich-Sicht schaltet nicht automatisch in die Schulter-Sicht")


def s_block_off():
    me()[0].call_method("SetBlockingMode", (False,))


def s_check_still():
    fp, auto = state("1 s nach dem Block")
    if fp:
        err("Ich-Sicht kommt zu früh zurück (Kampf eben erst vorbei)")


def s_check_back():
    fp, auto = state("nach dem Kampf")
    if not fp or auto:
        err("nach dem Kampf nicht zurück in der Ich-Sicht")


def s_third():
    me()[1].call_method("SetFirstPerson", (False, False))
    me()[0].call_method("SetBlockingMode", (True,))


def s_check_third():
    fp, auto = state("blockt in der Schulter-Sicht")
    me()[0].call_method("SetBlockingMode", (False,))
    if fp or auto:
        err("Blocken in der Schulter-Sicht verändert die Sicht")


# Review 06.10.: V (ToggleCameraMode) während der automatischen Kampf-Sicht hat Vorrang – die gewählte Sicht gilt sofort,
# die Automatik greift in diesem Kampf nicht mehr ein und das Kampfende zwingt keine Ich-Sicht zurück
def s_v_start():
    me()[1].call_method("SetFirstPerson", (True, False))
    me()[0].call_method("SetBlockingMode", (True,))


def s_v_press():
    fp, auto = state("V-Test: blockt in der Ich-Sicht")
    if fp or not auto:
        err("V-Test: Automatik schaltet beim Blocken nicht in die Schulter-Sicht")
    me()[1].call_method("ToggleCameraMode")   # V: zurück in die Ich-Sicht (speichert die Wahl – s_restore stellt sie wieder her)


def s_v_check1():
    fp, auto = state("V-Test: nach V im Kampf")
    if not fp:
        err("V im Kampf wirkt nicht – die Automatik schaltet gleich wieder in die Schulter-Sicht")
    me()[1].call_method("ToggleCameraMode")   # V nochmal: Schulter-Sicht gewählt


def s_v_check2():
    fp, auto = state("V-Test: zweites V im Kampf")
    if fp:
        err("zweites V im Kampf wählt nicht die Schulter-Sicht")
    me()[0].call_method("SetBlockingMode", (False,))


def s_v_check3():
    fp, auto = state("V-Test: nach dem Kampf")
    if fp or auto:
        err("nach dem Kampf zwingt die Automatik die Ich-Sicht zurück, obwohl V die Schulter-Sicht wählte")


def s_restore():
    # gespeicherte Wahl wiederherstellen (ToggleCameraMode im V-Test speichert)
    me()[1].call_method("SetFirstPerson", (bool(st.get("orig")), True))


STEPS = [(4.0, s_fp), (5.0, s_block_on), (5.8, s_check_combat), (6.0, s_block_off), (7.0, s_check_still),
         (11.0, s_check_back), (11.5, s_third), (12.5, s_check_third),
         (13.0, s_v_start), (13.8, s_v_press), (14.3, s_v_check1), (14.8, s_v_check2), (18.0, s_v_check3),
         (18.5, s_restore), (19.0, None)]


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
