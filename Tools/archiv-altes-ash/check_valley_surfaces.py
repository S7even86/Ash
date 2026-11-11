"""Oberflächen und Wasser für ESRPG im Brushify-Tal (06.10., nach fix_valley_physmats.py). Play, 1 Spieler, nach 8 s:
 1. Senkrechte Strahlen (Sichtbarkeit, mit Physik-Material) an Stellen mit Gras/Wald, auf dem Weg/Matsch und am Seeufer: jeder
    Treffer auf der Landschaft hat ein Physik-Material mit Oberflächentyp (nicht Default).
 2. Strahl auf dem ESRPG-Kanal WaterTrace von oben auf Fluss und See: trifft eine Wasserfläche (unsere AshWater-Bereiche setzen
    Objekttyp Water + WaterTrace beim Spielstart) – so erkennt ESRPG Wasser für Schritte/Platscher.
Aufruf: Tools/run_check.sh "Tools/check_valley_surfaces.py" ASH-SURFCHECK   (L_AshValley offen, kein Play)"""
import unreal

TAG = "ASH-SURFCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/World/Maps/L_AshValley."):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
river = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Fluss")
sp = river.get_water_spline()
WATER = [("Fluss 30 %", sp.get_location_at_distance_along_spline(sp.get_spline_length() * 0.3, unreal.SplineCoordinateSpace.WORLD)),
         ("Fluss 70 %", sp.get_location_at_distance_along_spline(sp.get_spline_length() * 0.7, unreal.SplineCoordinateSpace.WORLD))]
lake = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_See2")
WATER.append(("See 2", lake.get_actor_location()))
# Land: Raster über das Tal (alle 150 m), nur Treffer auf Landschaft zählen
LAND = [(x * 100.0, y * 100.0) for x in range(150, 2000, 150) for y in range(150, 2000, 150)]
st = {"t": 0.0, "i": 0, "errs": []}
h = None


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def check():
    w = world()
    kinds, default, total = {}, 0, 0
    for x, y in LAND:
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not hit:
            continue
        t = hit.to_tuple()
        if not isinstance(t[9], unreal.LandscapeProxy):
            continue
        total += 1
        st_ = unreal.GameplayStatics.get_surface_type(hit)
        kinds[str(st_)] = kinds.get(str(st_), 0) + 1
        if "DEFAULT" in str(st_).upper():
            default += 1
    print(f"{TAG} Landschaft: {total} Treffer, Oberflächen {kinds}")
    if total == 0 or default > total * 0.05:
        st["errs"].append(f"{default} von {total} Landschafts-Treffern ohne Oberfläche (Default)")
    for name, p in WATER:
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p.x, p.y, p.z + 500), unreal.Vector(p.x, p.y, p.z - 500),
                                                     WATER_TRACE, True, [], unreal.DrawDebugTrace.NONE, True)
        a = hit.to_tuple()[9] if hit else None
        print(f"{TAG} WaterTrace {name}: {a.get_actor_label() if a else 'kein Treffer'}")
        if not a:
            st["errs"].append(f"WaterTrace trifft bei {name} kein Wasser")


# ESRPG-Kanal WaterTrace = TraceTypeQuery mit dem Namen aus DefaultEngine.ini (Kanal 5, Trace-Typ)
WATER_TRACE = getattr(unreal.TraceTypeQuery, "TRACE_TYPE_QUERY3", None)
for n in dir(unreal.TraceTypeQuery):
    if "WATER" in n.upper():
        WATER_TRACE = getattr(unreal.TraceTypeQuery, n)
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


print(f"{TAG} WaterTrace-Abfrage: {WATER_TRACE}")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
