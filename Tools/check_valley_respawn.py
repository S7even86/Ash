"""Prüfung Tod und Wiedereinstieg auf dem Brushify-Tal (05.10., S7even „Alles“: Aufgabe 2). Play ohne Hauptmenü, 1 Spieler:
 A. Spieler mitten im Fluss getötet -> Wiedereinstieg (ESRPG BP_PlayerManagerComponent.RespawnPlayerCharacter_Server, wie der
    Knopf im Todesmenü): neue Figur gesteuert, höchstens 10 m neben einem PlayerStart_Ash_*, auf dem Boden (nicht schwebend,
    nicht im Wasser, läuft statt schwimmt), keine zweite lebende Figur.
 B. Spieler im Banditenlager (40 m vor dem Lager) getötet -> Wiedereinstieg am Start -> das Lager schläft nach zwei Takten
    (keine lebenden Banditen, weil der Start weiter als DeactivateRadius weg ist).
Aufruf: Tools/run_check.sh "Tools/check_valley_respawn.py" ASH-RESPAWNCHECK   (Tal offen, kein Play, Play auf 1 Spieler)"""
import math
import unreal

TAG = "ASH-RESPAWNCHECK"
MAP = "/Game/Ash/World/Maps/L_AshValley"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
CAMP = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshBanditCamp").generated_class()
BANDIT = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class()
PLAYER = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
MANAGER_C = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent").generated_class()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
river = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Fluss")
_sp = river.get_water_spline()
RIVER_SPOT = _sp.get_location_at_distance_along_spline(_sp.get_spline_length() * 0.45, unreal.SplineCoordinateSpace.WORLD)
st = {"t": 0.0, "i": 0, "errs": []}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def all_of(cls):
    return list(unreal.GameplayStatics.get_all_actors_of_class(world(), cls))


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def ground_below(l, ignore):
    hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(l.x, l.y, l.z + 200), unreal.Vector(l.x, l.y, l.z - 5000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else None


def put(l):
    pawn().set_actor_location(l, False, True)


def kill():
    p = pawn()
    st["dead"] = p
    p.call_method("ChangeHealth", (-100000.0, False, None))


def respawn():
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    mgr = pc.get_component_by_class(MANAGER_C)
    if not mgr:
        err("kein BP_PlayerManagerComponent am Controller")
        return
    print(f"{TAG} tot: {not st['dead'].get_editor_property('IsAlive')}; Wiedereinstieg")
    mgr.call_method("RespawnPlayerCharacter_Server")


def check_spawn(name):
    p = pawn()
    if not p or not p.get_controller():
        err(f"{name}: keine gesteuerte Figur nach dem Wiedereinstieg")
        return
    l = p.get_actor_location()
    starts = [a for a in all_of(unreal.PlayerStart) if a.get_actor_label().startswith("PlayerStart_Ash")] or all_of(unreal.PlayerStart)
    d = min(math.hypot(l.x - s.get_actor_location().x, l.y - s.get_actor_location().y) for s in starts) / 100
    g = ground_below(l, [p])
    half = p.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_half_height()
    above = (l.z - half - g) / 100 if g is not None else None
    mode = p.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property("movement_mode")
    living = [f for f in all_of(PLAYER) if f.get_editor_property("IsAlive")]
    print(f"{TAG} {name}: Figur bei X {l.x / 100:.0f} Y {l.y / 100:.0f} Z {l.z / 100:.1f}, {d:.1f} m vom Start, "
          f"{above if above is None else round(above, 2)} m über dem Boden, {mode}, lebende Figuren {len(living)}")
    if d > 10:
        err(f"{name}: Wiedereinstieg {d:.0f} m vom nächsten Startpunkt")
    if above is None or abs(above) > 0.5:
        err(f"{name}: Figur {above} m über dem Boden (schwebt oder steckt)")
    if mode != unreal.MovementMode.MOVE_WALKING:
        err(f"{name}: Bewegung {mode} statt Laufen (Wasser/Fallen?)")
    if len(living) != 1:
        err(f"{name}: {len(living)} lebende Spielfiguren")
    if st["dead"] == p:
        err(f"{name}: dieselbe Figur wie vor dem Tod")


def camp_alive():
    c = all_of(CAMP)[0]
    return [b for b in all_of(BANDIT) if b.get_editor_property("IsAlive")], c


def s_river():
    st["start"] = pawn().get_actor_location()
    put(unreal.Vector(RIVER_SPOT.x, RIVER_SPOT.y, RIVER_SPOT.z - 60))


def s_river_kill():
    mode = pawn().get_component_by_class(unreal.CharacterMovementComponent).get_editor_property("movement_mode")
    print(f"{TAG} im Fluss: {mode}")
    kill()


def s_camp():
    c = all_of(CAMP)[0].get_actor_location()
    x, y = c.x - 4000, c.y
    hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn()], unreal.DrawDebugTrace.NONE, True)
    put(unreal.Vector(x, y, hit.to_tuple()[4].z + 120))


def s_camp_kill():
    alive, c = camp_alive()
    print(f"{TAG} im Lager: {len(alive)} Banditen, aktiv {c.get_editor_property('Active')}")
    if not alive:
        err("Lager nicht besetzt, obwohl der Spieler 40 m davor steht")
    kill()


def s_camp_after():
    alive, c = camp_alive()
    print(f"{TAG} nach Wiedereinstieg am Start: {len(alive)} Banditen, aktiv {c.get_editor_property('Active')}, "
          f"ruhend {c.get_editor_property('DormantAlive')}")
    if alive:
        err(f"Lager schläft nicht: {len(alive)} Banditen leben, obwohl der Spieler am Start ist")


STEPS = [(8.0, s_river), (11.0, s_river_kill), (14.0, respawn), (18.0, lambda: check_spawn("Tod im Fluss")),
         (18.5, s_camp), (27.0, s_camp_kill), (30.0, respawn), (34.0, lambda: check_spawn("Tod im Lager")),
         (42.0, s_camp_after), (42.5, None)]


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
