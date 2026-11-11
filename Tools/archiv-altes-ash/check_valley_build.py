"""Kommt der Bau-Fix im Spiel an? (06.10., nach fix_valley_landscape_build.py) Play, 1 Spieler, 8 s: jeder Landschafts-Teil der
Spielwelt trägt den Tag IsLandscape (ESRPG ActorIsLandscape) und erzeugt Überlappungs-Ereignisse – am Actor und an jeder
Kollisions-Komponente (die Stützprüfung der Bauteile fragt Überlappungen ab). Ein Fundament wirklich setzen bleibt Handtest.
Aufruf: Tools/run_check.sh "Tools/check_valley_build.py" ASH-BAUCHECK   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-BAUCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
st = {"t": 0.0, "i": 0, "errs": []}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def check():
    lands = list(unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.LandscapeProxy))
    bad_comp = 0
    for a in lands:
        tags = [str(t) for t in a.tags]
        comps = a.get_components_by_class(unreal.LandscapeHeightfieldCollisionComponent)
        off = [c for c in comps if not c.get_editor_property("generate_overlap_events")]
        bad_comp += len(off)
        print(f"{TAG} {a.get_actor_label()}: Tag {'IsLandscape' in tags}, Kollisions-Teile {len(comps)}, ohne Überlappung {len(off)}")
        if "IsLandscape" not in tags or off:
            st["errs"].append(f"{a.get_actor_label()}: Tag {'IsLandscape' in tags}, {len(off)} Teile ohne Überlappung")
    if len(lands) < 5:
        st["errs"].append(f"nur {len(lands)} Landschafts-Teile in der Spielwelt")


STEPS = [(8.0, check), (8.5, None)]


def tick(dt):
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        print(f"{TAG} FAILED Ausnahme {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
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
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED: ' + ' | '.join(st['errs'])}")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    fn() if fn else les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
