"""Schwimmtest im Brushify-Tal (05.10., S7even: "mach, dass man da überall schwimmen kann"). Play, Spieler 1 nacheinander
mitten ins Wasser setzen (Fluss an 6 Stellen inkl. Stromschnelle und Schlucht, alle 3 Seen), je 3 s warten, dann prüfen:
Bewegungsart = Schwimmen. Ergebnis im Editor-Log (ASH-SWIM ... PASSED/FAILED).
Aufruf: Tools/run_check.sh "Tools/check_valley_swim.py" ASH-SWIM   (oder ue_remote.py, Ergebnis dann im Log)"""
import math
import unreal

TAG = "ASH-SWIM"
M = 100.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
river = acts["Ash_Fluss"]
sp = river.get_water_spline()
L = sp.get_spline_length()
SPOTS = []
for frac in (0.05, 0.15, 0.27, 0.45, 0.62, 0.95):          # Oberlauf, hinter See 1, Stromschnelle, Mitte, Unterlauf, Schlucht
    p = sp.get_location_at_distance_along_spline(L * frac, unreal.SplineCoordinateSpace.WORLD)
    SPOTS.append((f"Fluss {L * frac / M:.0f} m", p))
for name in ("Ash_See", "Ash_See1", "Ash_See2"):
    lk = acts[name]
    lsp = lk.get_water_spline()
    pts = [lsp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(lsp.get_number_of_spline_points())]
    c = unreal.Vector(sum(q.x for q in pts) / len(pts), sum(q.y for q in pts) / len(pts), lk.get_actor_location().z)
    SPOTS.append((name, c))
st = {"t": 0.0, "i": -1, "t0": 0.0, "res": []}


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
    if st["i"] == -1:
        if st["t"] > 8:
            st["i"], st["t0"] = 0, st["t"]
            place(0)
        return
    if st["i"] >= len(SPOTS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            bad = [r for r in st["res"] if "Schwimmen" not in r]
            unreal.log_warning(f"{TAG} " + "; ".join(st["res"]))
            unreal.log_warning(f"{TAG} {'PASSED' if not bad else 'FAILED'} ({len(SPOTS) - len(bad)}/{len(SPOTS)} schwimmen)")
        return
    if st["t"] - st["t0"] > 3:
        pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
        mode = pawn.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property("movement_mode")
        l = pawn.get_actor_location()
        name, p = SPOTS[st["i"]]
        st["res"].append(f"{name}: {'Schwimmen' if mode == unreal.MovementMode.MOVE_SWIMMING else str(mode)} "
                         f"(Figur {l.z / M - p.z / M:+.1f} m zum Spiegel)")
        st["i"] += 1
        st["t0"] = st["t"]
        if st["i"] < len(SPOTS):
            place(st["i"])
        else:
            les.editor_request_end_play()


def place(i):
    name, p = SPOTS[i]
    pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
    pawn.set_actor_location(unreal.Vector(p.x, p.y, p.z - 60.0), False, True)


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet, {len(SPOTS)} Stellen")
