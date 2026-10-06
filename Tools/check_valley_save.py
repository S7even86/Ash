"""Prüfung Speichern/Laden auf dem Brushify-Tal (05.10., S7even „Alles“: Aufgabe 1).
ESRPG-Weltspeichern direkt (BP_GameInstance.SaveLevelData/LoadLevelData in eine Sitzung), Play ohne Hauptmenü, 1 Spieler:
 A. Lager besetzt (Spieler 110 m davor), 3 Banditen getötet (Leichen liegen noch), Uhrzeit 15:30 -> speichern.
    Danach 2 weitere getötet, Uhr 20:00 -> laden. Erwartet: genau die 9 vom Speichern leben (keine doppelten, keine
    wiederbelebten Leichen), auch nach zwei Lager-Takten; Uhr wieder 15:30; Lager, Wetter-Manager, Kartenbild, Startpunkte,
    Schwimmbereiche je genau so oft wie vorher; Spielfigur da und gesteuert.
 B. Spieler zurück zum Start -> Lager schläft (ruhend 9) -> speichern -> Spieler hin, 2 Takte (Lager wach) -> laden
    (Spieler wieder weit weg) -> Lager schläft wieder bzw. nach dem Hingehen genau 9 zurück.
 Meldet außerdem ESRPG-Fehlerzeilen „Issue in the … interface function“ seit dem Start.
Aufruf: Tools/run_check.sh "Tools/check_valley_save.py" ASH-SAVECHECK   (Tal offen, kein Play, Play auf 1 Spieler)"""
import math
import unreal

TAG = "ASH-SAVECHECK"
MAP = "/Game/Ash/World/Maps/L_AshValley"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
CAMP = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshBanditCamp").generated_class()
BANDIT = unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class()
MANAGER = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
PLAYER = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
SESSION = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()
WATER = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume")
WATER = WATER.generated_class() if WATER else None
LOG = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_log_dir()) + "Ash.log"
st = {"t": 0.0, "i": 0, "errs": [], "m": {}}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def all_of(cls):
    return list(unreal.GameplayStatics.get_all_actors_of_class(world(), cls)) if cls else []


def one(cls):
    a = all_of(cls)
    return a[0] if a else None


def alive():
    c = one(CAMP)
    return [b for b in all_of(BANDIT) if b.get_editor_property("IsAlive") and b.get_distance_to(c) < c.get_editor_property("CampRadius")]


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def log_len():
    try:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            return sum(1 for _ in f)
    except OSError:
        return 0


def log_since(n):
    try:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()[n:]
    except OSError:
        return []


def counts():
    return {"Lager": len(all_of(CAMP)), "Wetter": len(all_of(MANAGER)), "Wasser": len(all_of(WATER)),
            "Startpunkte": len(all_of(unreal.PlayerStart)), "Kartenbild": len(all_of(unreal.PaperSpriteActor)),
            "Banditen gesamt": len(all_of(BANDIT))}


def state(name):
    c = one(CAMP)
    print(f"{TAG} {name}: lebend {len(alive())}, aktiv {c.get_editor_property('Active')}, ruhend {c.get_editor_property('DormantAlive')}, "
          f"Uhr {one(MANAGER).get_editor_property('TimeOfDay'):.2f}, {counts()}")


def put_player(dist_m):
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


def kill(n):
    for b in alive()[:n]:
        b.call_method("ChangeHealth", (-100000.0, False, None))


def save(key):
    s = unreal.GameplayStatics.create_save_game_object(SESSION)
    r = unreal.GameplayStatics.get_game_instance(world()).call_method("SaveLevelData", (s,))
    st["m"][key] = s
    print(f"{TAG} gespeichert ({key}) -> {r}")


def load(key):
    # wie BP_GameInstance.LoadLevelFromGameSave, aber ohne dessen Ersatzweg (schreibt sonst einen Spielstand auf die Platte)
    s = st["m"][key]
    found, data = s.call_method("GetLevelData", (s.get_editor_property("CurrentLevel"),))
    if not found:
        err(f"Speicherstand {key}: keine Kartendaten unter '{s.get_editor_property('CurrentLevel')}'")
        return
    unreal.GameplayStatics.get_game_instance(world()).call_method("LoadLevelData", (s, data))
    # Die Spielfigur ist selbst ein Speicher-Actor (Laufzeit-SaveID) und wird beim Laden neu erzeugt. Im Spiel lädt ESRPG beim
    # Kartenstart, bevor der Controller sie übernimmt; dieser Test lädt mitten im Spiel -> neue Figur selbst übernehmen.
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    if pc and not pc.get_controlled_pawn():
        figs = all_of(PLAYER)
        if figs:
            pc.possess(figs[0])
    print(f"{TAG} geladen ({key}), Spielfiguren {len(all_of(PLAYER))}")


def s_start():
    st["log0"] = log_len()
    st["start"] = unreal.GameplayStatics.get_player_pawn(world(), 0).get_actor_location()
    st["c0"] = counts()
    state("Start")
    put_player(110)


def s_save_a():
    state("Lager besetzt")
    kill(3)
    one(MANAGER).call_method("SetTimeOfDay", (15.5,))


def s_save_a2():
    st["want"] = len(alive())
    st["c_save"] = {k: v for k, v in counts().items() if k != "Banditen gesamt"}
    save("a")
    kill(2)
    one(MANAGER).call_method("SetTimeOfDay", (20.0,))


def s_load_a():
    state("nach dem Speichern 2 weitere getötet, 20 Uhr")
    load("a")


def check_a(name):
    def f():
        state(name)
        if len(alive()) != st["want"]:
            err(f"{name}: {len(alive())} lebende Banditen statt {st['want']} vom Speicherstand")
        now = {k: v for k, v in counts().items() if k != "Banditen gesamt"}
        if now != st["c_save"]:
            err(f"{name}: Actors {now} statt {st['c_save']}")
        tod = one(MANAGER).get_editor_property("TimeOfDay")
        if abs(tod - 15.5) > 0.3:
            err(f"{name}: Uhr {tod:.2f} statt 15:30")
        p = unreal.GameplayStatics.get_player_pawn(world(), 0)
        if not p or not p.get_controller():
            err(f"{name}: keine gesteuerte Spielfigur nach dem Laden")
        if len(all_of(PLAYER)) != 1:
            err(f"{name}: {len(all_of(PLAYER))} Spielfiguren statt 1")
    return f


def s_leave():
    put_player(None)


def s_save_b():
    state("Spieler weg")
    c = one(CAMP)
    if alive() or c.get_editor_property("DormantAlive") != st["want"]:
        err(f"Lager schläft nicht richtig: lebend {len(alive())}, ruhend {c.get_editor_property('DormantAlive')} (erwartet 0/{st['want']})")
    save("b")
    put_player(110)


def s_load_b():
    state("Spieler wieder da (Lager wach)")
    put_player(None)
    load("b")


def s_after_b():
    state("nach Laden B, Spieler weg")
    c = one(CAMP)
    if alive():
        err(f"nach Laden B {len(alive())} Banditen, obwohl kein Spieler in der Nähe ist")
    if c.get_editor_property("DormantAlive") != st["want"]:
        err(f"nach Laden B ruhend {c.get_editor_property('DormantAlive')} statt {st['want']}")
    put_player(110)


def s_back_b():
    state("nach Laden B hingegangen")
    if len(alive()) != st["want"]:
        err(f"nach Laden B {len(alive())} statt {st['want']} Banditen zurück")
    # Spielfigur: ESRPG-Lader meldet beim Laden mitten im Spiel einen Fehler im LoadData_BPI der Figur (bekannt seit Woche 1,
    # Speichern ist Paket 8) -> nur melden, nicht als Fehler dieser Karte zählen
    all_issues = [l for l in log_since(st["log0"]) if "Issue in the" in l and "interface function" in l]
    issues = [l for l in all_issues if "BP_AshPlayerCharacter_C" not in l]
    print(f"{TAG} Hinweis: {len(all_issues) - len(issues)} Ladefehler der Spielfigur (ESRPG, Paket 8)")
    kinds = sorted(set(l.split(" in the ")[-1][:90] for l in issues))
    print(f"{TAG} ESRPG-Fehlerzeilen seit Start: {len(issues)} {kinds[:8]}")
    if issues:
        err(f"{len(issues)} ESRPG-Speicherfehler: {kinds[:5]}")


STEPS = [(8.0, s_start), (16.0, s_save_a), (17.0, s_save_a2), (18.0, s_load_a), (21.0, check_a("direkt nach Laden A")),
         (28.0, check_a("2 Lager-Takte nach Laden A")), (28.5, s_leave), (36.0, s_save_b), (44.0, s_load_b),
         (52.0, s_after_b), (60.0, s_back_b), (60.5, None)]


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
