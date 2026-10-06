"""Prüfung Banditenlager mit Nähe-Aktivierung (Paket 7b Task 7, BP_AshBanditCamp; 05.10. S7even: KI nur in Spielernähe).
Play ohne Laden, Spieler 1 wird umhergesetzt:
 1. Start (Spieler weit weg): niemand im Lager, Lager ruht.
 2. Spieler 110 m vors Lager (< ActivateRadius) -> nach dem nächsten Takt voll besetzt (so viele wie Plätze).
 3. 5 Banditen getötet, einer als Nachzügler 60 m außerhalb CampRadius gesetzt (läuft einem Spieler hinterher), Spieler zurück
    zum Start (> DeactivateRadius) -> Lager schläft: keine lebenden Banditen mehr auf der ganzen Karte (auch der Nachzügler nicht),
    DormantAlive = Überlebende samt Nachzügler; Bildrate dabei gemessen.
 4. Spieler wieder hin -> genau die Überlebenden sind zurück.
 5. Alle getötet -> EmptySinceDay = Spieltag.  6. 4 Tage vorgespult -> weiterhin leer.  7. 1 weiterer Tag (5 = RespawnDays)
    -> wieder voll besetzt.
Aufruf: Tools/run_check.sh "Tools/check_bandit_camp.py [Karte]" ASH-CAMPCHECK   (Karte offen, kein Play)"""
import math
import sys
import unreal

TAG = "ASH-CAMPCHECK"
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/World/Maps/L_AshValley"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
CAMP = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshBanditCamp").generated_class()
BANDIT = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class()
MANAGER = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "i": 0, "errs": [], "frames": 0, "ft": 0.0, "measure": False}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def one(cls):
    a = list(unreal.GameplayStatics.get_all_actors_of_class(world(), cls))
    return a[0] if a else None


def alive():
    c = one(CAMP)
    return [b for b in unreal.GameplayStatics.get_all_actors_of_class(world(), BANDIT)
            if b.get_editor_property("IsAlive") and b.get_distance_to(c) < c.get_editor_property("CampRadius")]


def expected():
    c = one(CAMP)
    return sum(len(c.get_editor_property(k)) for k in ("MeleeSpots", "ArcherSpots", "LeaderSpots"))


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def state(name):
    c, m = one(CAMP), one(MANAGER)
    print(f"{TAG} {name}: lebend {len(alive())}, aktiv {c.get_editor_property('Active')}, ruhend {c.get_editor_property('DormantAlive')}, "
          f"EmptySinceDay {c.get_editor_property('EmptySinceDay')}, Tag {m.get_editor_property('DayCount')}")


def put_player(dist_m):
    """Spieler dist_m vor das Lager (Richtung Kartenmitte); None = zurück zum Startpunkt."""
    w = world()
    p = unreal.GameplayStatics.get_player_pawn(w, 0)
    if dist_m is None:
        l = st["start"]
    else:
        c = one(CAMP).get_actor_location()
        dx, dy = 102000 - c.x, 102000 - c.y
        ln = math.hypot(dx, dy) or 1
        x, y = c.x + dx / ln * dist_m * 100, c.y + dy / ln * dist_m * 100
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p], unreal.DrawDebugTrace.NONE, True)
        l = unreal.Vector(x, y, hit.to_tuple()[4].z + 120)
    p.set_actor_location(l, False, True)


def s_start():
    st["start"] = unreal.GameplayStatics.get_player_pawn(world(), 0).get_actor_location()
    state("Start, Spieler weit weg")
    if alive() or one(CAMP).get_editor_property("Active"):
        err("Lager schon besetzt, obwohl kein Spieler in der Nähe ist")
    put_player(110)


def s_full():
    state("Spieler 110 m vor dem Lager")
    if len(alive()) != expected():
        err(f"{len(alive())} statt {expected()} Banditen, wenn ein Spieler kommt")


def s_kill5_leave():
    for b in alive()[:5]:
        b.call_method("ChangeHealth", (-100000.0, False, None))
    st["after_kill"] = expected() - 5
    # Nachzügler (Review 05.10.): ein Überlebender weit außerhalb des Lager-Umkreises
    c = one(CAMP)
    b, cl = alive()[0], c.get_actor_location()
    r = c.get_editor_property("CampRadius") + 6000
    x, y = cl.x - r, cl.y
    hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [b], unreal.DrawDebugTrace.NONE, True)
    b.set_actor_location(unreal.Vector(x, y, hit.to_tuple()[4].z + 120), False, True)   # auf den Boden (sonst fiel er durch)
    print(f"{TAG} Nachzügler {b.get_name()} bei X {x / 100:.0f} Y {y / 100:.0f} ({r / 100:.0f} m vom Lager)")
    put_player(None)


def all_alive():
    return [b for b in unreal.GameplayStatics.get_all_actors_of_class(world(), BANDIT) if b.get_editor_property("IsAlive")]


def s_sleeping():
    state("5 getötet, Spieler wieder am Start")
    c = one(CAMP)
    if all_alive():
        err(f"{len(all_alive())} Banditen noch auf der Karte (Nachzügler?), obwohl alle Spieler weit weg sind")
    if c.get_editor_property("DormantAlive") != st["after_kill"]:
        err(f"Lager merkt {c.get_editor_property('DormantAlive')} statt {st['after_kill']} Überlebende")
    st["measure"], st["frames"], st["ft"] = True, 0, 0.0


def s_fps_back():
    st["measure"] = False
    print(f"{TAG} Bildrate mit schlafendem Lager {st['frames'] / max(st['ft'], 0.001):.0f} fps")
    put_player(110)


def s_survivors():
    state("Spieler wieder vor dem Lager")
    if len(alive()) != st["after_kill"]:
        err(f"{len(alive())} statt {st['after_kill']} Überlebende zurück")


def s_kill():
    for b in alive():
        b.call_method("ChangeHealth", (-100000.0, False, None))


def s_empty():
    state("alle getötet")
    c, m = one(CAMP), one(MANAGER)
    if alive():
        err(f"{len(alive())} Banditen leben noch")
    if c.get_editor_property("EmptySinceDay") != m.get_editor_property("DayCount"):
        err("Lager hat den Tag des Leerwerdens nicht gemerkt")


def skip(n):
    def f():
        for _ in range(n):    # SkipToMorning zählt den Tag nur weiter, wenn es schon nach dem Morgen ist
            one(MANAGER).call_method("SetTimeOfDay", (12.0,))
            one(MANAGER).call_method("SkipToMorning")
    return f


def s_still_empty():
    state("4 Tage später")
    if alive():
        err("Lager vor Ablauf von RespawnDays neu besetzt")


def s_refilled():
    state("5 Tage später")
    if len(alive()) != expected():
        err(f"{len(alive())} statt {expected()} Banditen nach 5 Tagen")


STEPS = [(8.0, s_start), (16.0, s_full), (16.5, s_kill5_leave), (24.0, s_sleeping), (30.0, s_fps_back), (38.0, s_survivors),
         (38.5, s_kill), (45.0, s_empty), (45.5, skip(4)), (52.0, s_still_empty), (52.5, skip(1)), (60.0, s_refilled), (60.5, None)]


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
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
    if st["measure"]:
        st["frames"] += 1
        st["ft"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    fn() if fn else les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
