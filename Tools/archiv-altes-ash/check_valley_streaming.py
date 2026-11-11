"""Streaming im Brushify-Tal (05.10. nachts, S7even: "Streaming müsste an sein"; Anleitung Abschnitt 13).
Python kann bEnableStreaming nicht lesen -> im Spiel messen. Play, 1 Spieler:
 1. Start: im Editor räumlich geladene Objekte (is_spatially_loaded) zählen, die weiter als 700 m vom Start liegen; im Spiel
    dürfen davon (fast) keine geladen sein (Ladebereich 500 m). Immer geladen sein müssen: 4 Landschafts-Teile, Ash_Fluss,
    Ash_See*, Hintergrundberge (S_FantasyMountain*), Himmel, Lager-Verwalter, Kartenbild, Schwimmbereiche.
 2. Spieler ans andere Ende des Tals (weitestes räumlich geladenes Objekt) -> nach 12 s sind Objekte dort geladen, die am Start
    fehlten.
Aufruf: Tools/run_check.sh "Tools/check_valley_streaming.py [--server]" ASH-STREAMCHECK   (Tal offen, kein Play, 1 Spieler)"""
import math
import unreal

TAG = "ASH-STREAMCHECK"
MAP = "/Game/Ash/World/Maps/L_AshValley"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
# Testspiel läuft als Listen-Server; ein Server lädt ohne Server-Streaming die ganze Karte (06.10. gefunden). Für die Prüfung
# nur in dieser Editor-Sitzung einschalten (Projekteinstellung bleibt): wp.Runtime.EnableServerStreaming 2 = nur im PIE
SERVER = "--server" in __import__("sys").argv
if SERVER:
    for cmd in ("wp.Runtime.EnableServerStreaming 2", "wp.Runtime.EnableServerStreamingOut 1"):
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), cmd)
if not ues.get_editor_world().get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
# Editor-Seite: Lage aller Actors aus den World-Partition-Beschreibungen (auch nicht geladene)
wpl = unreal.WorldPartitionBlueprintLibrary
descs = wpl.get_actor_descs()
start = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "PlayerStart_Ash_1").get_actor_location()
spatial, always = [], []
for d in descs:
    b = d.get_editor_property("bounds")
    c = (b.min + b.max) * 0.5
    name = str(d.get_editor_property("label") or d.get_editor_property("name"))
    (spatial if d.get_editor_property("is_spatially_loaded") else always).append((name, c, str(d.get_editor_property("guid"))))
far = [(n, c) for n, c, _ in spatial if math.hypot(c.x - start.x, c.y - start.y) > 70000]
# nur Objekte auf der Landschaft (0..2050 m); Brushify-Hintergrundflächen liegen bis 16 km draußen
on_map = [e for e in spatial if 0 <= e[1].x <= 205000 and 0 <= e[1].y <= 205000]
farthest = max(on_map, key=lambda e: math.hypot(e[1].x - start.x, e[1].y - start.y))
print(f"{TAG} Editor: {len(descs)} Actors, räumlich geladen {len(spatial)}, immer geladen {len(always)}, "
      f"weiter als 700 m vom Start {len(far)}; weitestes {farthest[0]} {math.hypot(farthest[1].x - start.x, farthest[1].y - start.y) / 100:.0f} m")
st = {"t": 0.0, "i": 0, "errs": []}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def pie_labels():
    return {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor)}


def near_far(acts, ref, r):
    n = f = 0
    for a in acts.values():
        l = a.get_actor_location()
        if math.hypot(l.x - ref.x, l.y - ref.y) > r:
            f += 1
        else:
            n += 1
    return n, f


def s_start():
    acts = pie_labels()
    st["start_labels"] = set(acts)
    far_loaded = [n for n, _ in far if n in acts]
    print(f"{TAG} Start: {len(acts)} Actors in der Spielwelt; von {len(far)} weit entfernten räumlichen Objekten geladen: {len(far_loaded)}")
    if far and len(far_loaded) > len(far) * 0.1:
        err(f"Streaming wirkt nicht: {len(far_loaded)} von {len(far)} Objekten > 700 m sind geladen (z. B. {far_loaded[:3]})")
    land = [a for a in acts.values() if isinstance(a, unreal.LandscapeProxy)]
    need = ["Ash_Fluss", "Ash_See", "Ash_See1", "Ash_See2", "Ash_Kartenbild_Tal", "Ash_Banditenlager_Verwalter"]
    missing = [n for n in need if n not in acts]
    mountains = [n for n in acts if n.startswith("S_FantasyMountain")]
    water = [n for n in acts if n.startswith("AshWater_")]
    print(f"{TAG} immer da: Landschaft {len(land)}, Berge {len(mountains)}, Schwimmbereiche {len(water)}, fehlend {missing}")
    if len(land) < 4 or missing or not mountains or len(water) < 700:
        err(f"Fehlt in der Spielwelt: Landschaft {len(land)}/4, {missing}, Berge {len(mountains)}, Schwimmbereiche {len(water)}")
    p = unreal.GameplayStatics.get_player_pawn(world(), 0)
    c = farthest[1]
    hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(c.x, c.y, 60000), unreal.Vector(c.x, c.y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z + 200 if hit else c.z + 500
    p.set_actor_location(unreal.Vector(c.x, c.y, z), False, True)
    st["far_pos"] = unreal.Vector(c.x, c.y, z)


def s_far():
    acts = pie_labels()
    new = set(acts) - st["start_labels"]
    gone = st["start_labels"] - set(acts)
    print(f"{TAG} am anderen Ende: {len(acts)} Actors, neu geladen {len(new)}, entladen {len(gone)}")
    if not new:
        err("am anderen Ende wurde nichts nachgeladen")
    if farthest[0] not in acts:
        err(f"{farthest[0]} direkt am Spieler ist nicht geladen")


STEPS = [(15.0, s_start), (30.0, s_far), (30.5, None)]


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
