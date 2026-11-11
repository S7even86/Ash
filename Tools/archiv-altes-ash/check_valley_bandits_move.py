"""Bewegen sich die Banditen im Brushify-Tal auf den Spieler zu? (05.10., Banditendorf; braucht das Navigationsnetz der Karte)
Play: Spieler 100 m vors Lager (besetzt erst in Spielernähe), 8 s warten, Spieler 6 m vor einen Nahkämpfer im unteren Dorf setzen, 12 s warten. Erwartet: mindestens ein
Bandit ist > 3 m gelaufen und näher am Spieler als vorher. Ergebnis im Editor-Log (ASH-BMOVE ... PASSED/FAILED).
Aufruf: Tools/run_check.sh "Tools/check_valley_bandits_move.py" ASH-BMOVE"""
import math
import unreal

TAG = "ASH-BMOVE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
BANDIT = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class()
CAMP = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshBanditCamp").generated_class()
h = None
st = {"t": 0.0, "phase": 0, "start": {}}


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (Review 05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        unreal.log_warning(f"{TAG} FAILED Ausnahme {e!r}")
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
    if st["phase"] == 0 and st["t"] > 4 and not st.get("near"):
        # das Lager besetzt erst, wenn ein Spieler näher als ActivateRadius kommt (Review 05.10.: Prüfung fand sonst keine Banditen)
        w = world()
        c = unreal.GameplayStatics.get_all_actors_of_class(w, CAMP)[0].get_actor_location()
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        x, y = c.x - 10000, c.y
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
        pawn.set_actor_location(unreal.Vector(x, y, hit.to_tuple()[4].z + 120), False, True)
        st["near"] = True
    elif st["phase"] == 0 and st["t"] > 12:
        w = world()
        bs = list(unreal.GameplayStatics.get_all_actors_of_class(w, BANDIT))
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        if not bs:
            unreal.log_warning(f"{TAG} FAILED keine Banditen")
            st["phase"] = 9
            les.editor_request_end_play()
            return
        # ein Nahkämpfer im unteren Dorf (Bandit_Nah_4..7 liegen westlich, x < 1370 m), Spieler 6 m vor ihn
        melee = [x for x in bs if "Melee" in x.get_class().get_name()]
        b = min(melee or bs, key=lambda x: x.get_actor_location().x)
        bl = b.get_actor_location()
        fwd = b.get_actor_forward_vector()
        pawn.set_actor_location(unreal.Vector(bl.x + fwd.x * 600, bl.y + fwd.y * 600, bl.z + 100), False, True)
        st["target"] = b.get_name()
        st["start"] = {x.get_name(): x.get_actor_location() for x in bs}
        st["p"] = pawn.get_actor_location()
        st["phase"], st["t0"] = 1, st["t"]
    elif st["phase"] == 1 and st["t"] - st["t0"] > 12:
        w = world()
        pl = unreal.GameplayStatics.get_player_pawn(w, 0).get_actor_location()
        moved = []
        for x in unreal.GameplayStatics.get_all_actors_of_class(w, BANDIT):
            a = st["start"].get(x.get_name())
            if a is None:
                continue
            l = x.get_actor_location()
            d = math.hypot(l.x - a.x, l.y - a.y) / 100
            if d > 3 and math.hypot(l.x - pl.x, l.y - pl.y) < math.hypot(a.x - pl.x, a.y - pl.y):
                moved.append(f"{x.get_name()} {d:.0f} m")
        unreal.log_warning(f"{TAG} {len(st['start'])} Banditen, Ziel {st['target']}, zum Spieler gelaufen: {moved}")
        unreal.log_warning(f"{TAG} {'PASSED' if moved else 'FAILED'}")
        st["phase"] = 9
        les.editor_request_end_play()
    elif st["phase"] == 9 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
