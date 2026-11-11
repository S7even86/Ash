"""Prüfung Kampfecke (L_AshTests_V2, Tools/place_kampfecke.py): Spieler 14 m hinter Kampfecke_Start (ca. 8 m vor die Nahkämpfer) setzen; nach 12 s müssen die Banditen
der Ecke (Tag AshKampfecke) mindestens 3 m näher am Spieler sein (KI aktiv, greift an) und die Prüf-Banditen (Tag
AshKampfBandit, KI aus) dürfen sich nicht bewegt haben (Ecke stört die übrigen Prüfungen nicht).
Aufruf: Tools/run_check.sh Tools/check_kampfecke.py ASH-KAMPFECKECHECK"""
import unreal

TAG = "ASH-KAMPFECKECHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "errs": [], "d0": {}, "p0": {}}


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], PC) if p.is_locally_controlled()][0]


def tagged(t):
    return list(unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], t))


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def start():
    w = worlds()[0]
    spot = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "Kampfecke_Start"][0]
    p = host()
    p.set_actor_location(spot.get_actor_location() + unreal.Vector(1400, 0, 50), False, True)   # ca. 8 m vor die Nahkämpfer (Sichtweite)
    ecke = tagged("AshKampfecke")
    if len(ecke) != 4:
        err(f"{len(ecke)} statt 4 Banditen in der Kampfecke")
    for b in ecke:
        st["d0"][b.get_actor_label()] = b.get_distance_to(p)
        if b.get_controller() is None:
            err(f"{b.get_actor_label()} hat keinen KI-Controller")
    for b in tagged("AshKampfBandit"):
        st["p0"][b.get_actor_label()] = b.get_actor_location()
    print(f"{TAG} Start: Spieler an der Ecke, Abstände {[round(v / 100, 1) for v in st['d0'].values()]} m")


def check():
    p = host()
    closer = []
    for b in tagged("AshKampfecke"):
        d0, d1 = st["d0"].get(b.get_actor_label(), 0), b.get_distance_to(p)
        print(f"{TAG} {b.get_actor_label()}: {d0 / 100:.1f} m -> {d1 / 100:.1f} m")
        if d0 - d1 >= 300:
            closer.append(b.get_actor_label())
    if len(closer) < 2:
        err(f"nur {len(closer)} Banditen kamen näher (erwartet mindestens 2 Nahkämpfer/Anführer)")
    for b in tagged("AshKampfBandit"):
        moved = (b.get_actor_location() - st["p0"][b.get_actor_label()]).length()
        if moved > 50:
            err(f"Prüf-Bandit {b.get_actor_label()} hat sich {moved / 100:.1f} m bewegt")


STEPS = [(4.0, start), (16.0, check), (16.5, None)]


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
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
