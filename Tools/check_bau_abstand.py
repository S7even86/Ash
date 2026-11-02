# Handtest 02.11.: Der große Stall darf in der Bauvorschau nicht die Figur umschließen, kleine Teile bleiben am Blickpunkt, der Hammer behält seine Reichweite.
# Aufruf: Tools/run_check.sh Tools/check_bau_abstand.py ASH-BAUABSTAND   (Editor offen, kein Play, Karte L_AshTests_V2)
import unreal

TAG = "ASH-BAUABSTAND"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GS = unreal.GameplayStatics
DTB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
errs, st = [], {"t": 0.0, "i": 0}


def soll(ok, text):
    print(TAG, "ok" if ok else "FEHLER", text)
    if not ok:
        errs.append(text)


def welt():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)[0]


def teile():
    w = welt()
    pc = GS.get_player_controller(w, 0)
    return w, pc, GS.get_player_pawn(w, 0), pc.get_components_by_class(BC)[0]


def blick(pitch):
    w, pc, pl, bc = teile()
    pc.set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=0))


def start():
    w, pc, pl, bc = teile()
    p = next(a for a in GS.get_all_actors_of_class(w, unreal.TargetPoint) if a.get_actor_label() == "V2_bauen_P1").get_actor_location()
    pl.set_actor_location(p, False, False)
    blick(-25)
    bc.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name="Ash_Stall_Holz"),))


def lage():
    w, pc, pl, bc = teile()
    v = bc.get_editor_property("BuildingObject")
    d = v.get_actor_location() - pl.get_actor_location()
    return v, (d.x ** 2 + d.y ** 2) ** 0.5, d.z, bc.get_editor_property("TraceDistance")


def nah():
    v, d, z, r = lage()
    print(TAG, "Stall bei Blick nach unten: Abstand", round(d), "Höhe zur Figur", round(z), "Strahl", r, "grün", v.call_method("CheckBuildStatus", (None,)))
    soll(d >= 1035 + 100, f"Figur steht außerhalb des Stalls: {d:.0f} cm")
    soll(d < 1500, f"Stall steht nicht unnötig weit weg: {d:.0f} cm")
    soll(abs(z) < 300, f"Stall liegt auf dem Boden: {z:.0f} cm zur Figur")
    soll(r == 3000.0, f"Blickstrahl für den Stall reicht weit: {r}")
    st["nah"] = d
    blick(-5)


def fern():
    v, d, z, r = lage()
    print(TAG, "Stall bei flachem Blick: Abstand", round(d))
    soll(d > st["nah"] + 100, f"Vorschau folgt dem flachen Blick: {d:.0f} cm")


def frei():   # eine freie Stelle suchen und die Figur so stellen, dass die Vorschau dort landet
    w, pc, pl, bc = teile()
    v = bc.get_editor_property("BuildingObject")
    mitte = pl.get_actor_location()
    for dx, dy in sorted(((i * 500.0, j * 500.0) for i in range(-8, 9) for j in range(-8, 9)), key=lambda q: q[0] ** 2 + q[1] ** 2):
        h_ = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(mitte.x + dx, mitte.y + dy, 8000), unreal.Vector(mitte.x + dx, mitte.y + dy, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pl, v], unreal.DrawDebugTrace.NONE, True)
        o = unreal.Vector(mitte.x + dx, mitte.y + dy, h_.to_tuple()[4].z if h_ else mitte.z)
        v.set_actor_location_and_rotation(o, unreal.Rotator(0, 0, 0), False, True)
        if v.call_method("CheckBuildStatus", (None,)):
            print(TAG, "freie Stelle", [round(c) for c in o.to_tuple()])
            pl.set_actor_location(o + unreal.Vector(-1271, 0, 200), False, False)
            blick(-25)
            st["frei"] = o
            return
    soll(False, "keine freie Stelle gefunden")


def gruen():
    v, d, z, r = lage()
    e = v.get_actor_location() - st["frei"]
    print(TAG, "an freier Stelle: Abstand", round(d), "Abweichung", round((e.x ** 2 + e.y ** 2) ** 0.5), "Status", teile()[3].call_method("GetBuildingStatus"), "grün", v.call_method("CheckBuildStatus", (None,)))
    soll(bool(v.call_method("CheckBuildStatus", (None,))), "Vorschau ist vor der Figur grün und lässt sich setzen")
    teile()[3].call_method("CancelBuild")
    blick(-25)
    teile()[3].call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name="Ash_Zaun"),))


def klein():
    v, d, z, r = lage()
    print(TAG, "Zaun: Abstand", round(d), "Strahl", r)
    soll(d < 600, f"kleines Teil bleibt am Blickpunkt: {d:.0f} cm")
    soll(r == 1000.0, f"Strahl für kleine Teile unverändert: {r}")
    teile()[3].call_method("CancelBuild")


STEPS = [(5, start), (7, nah), (9, fern), (10, frei), (12, gruen), (14, klein), (15, None)]


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler) {errs}")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        soll(False, f"Ausnahme in {fn.__name__}: {e}")
        st["i"] = len(STEPS) - 1


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
