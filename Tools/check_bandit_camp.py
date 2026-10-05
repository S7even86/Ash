"""Prüfung Banditenlager (Paket 7b Task 7, BP_AshBanditCamp im neuen Tal): Play ohne Laden.
1. 8 s nach Start: 6 lebende Banditen im Lager.  2. Alle getötet (ESRPG ChangeHealth) -> nach dem nächsten Lager-Takt
EmptySinceDay = Spieltag, keine neuen Banditen.  3. 4 Tage vorgespult (SkipToMorning) -> weiterhin leer.
4. 1 weiterer Tag (5 = RespawnDays) -> nach dem nächsten Takt wieder 6.
Aufruf: Tools/run_check.sh Tools/check_bandit_camp.py ASH-CAMPCHECK   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-CAMPCHECK"
import sys
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/Dev/Maps/L_AshValley_Alt"   # neues Tal: /Game/Ash/World/Maps/L_AshValley (05.10.)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
CAMP = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshBanditCamp").generated_class()
BANDIT = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class()
MANAGER = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "i": 0, "errs": []}


def world():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return ws[0]


def one(cls):
    a = list(unreal.GameplayStatics.get_all_actors_of_class(world(), cls))
    return a[0] if a else None


def alive():
    c = one(CAMP)
    return [b for b in unreal.GameplayStatics.get_all_actors_of_class(world(), BANDIT)
            if b.get_editor_property("IsAlive") and b.get_distance_to(c) < c.get_editor_property("CampRadius")]


def expected():
    """So viele Banditen, wie das Lager Plätze hat (05.10.: Banditendorf 12 statt 6)."""
    c = one(CAMP)
    return sum(len(c.get_editor_property(k)) for k in ("MeleeSpots", "ArcherSpots", "LeaderSpots"))


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def state(name):
    c, m = one(CAMP), one(MANAGER)
    print(f"{TAG} {name}: lebend {len(alive())}, EmptySinceDay {c.get_editor_property('EmptySinceDay')}, Tag {m.get_editor_property('DayCount')}")


def s_spawned():
    state("Start")
    if len(alive()) != expected():
        err(f"{len(alive())} statt {expected()} Banditen nach dem Start")


def s_kill():
    for b in alive():
        b.call_method("ChangeHealth", (-100000.0, False, None))


def s_empty():
    state("nach Töten")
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


STEPS = [(8.0, s_spawned), (8.5, s_kill), (15.0, s_empty), (15.5, skip(4)), (22.0, s_still_empty), (22.5, skip(1)),
         (30.0, s_refilled), (30.5, None)]


def tick(dt):
    st["t"] += dt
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
        err(f"Ausnahme: {e} in {fn.__name__ if fn else 'Ende'}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
