"""Sichtprüfung Fluss im Play (neues Tal): Spieler an die Dorfbrücke setzen, Blick flussabwärts, Bildschirmfoto
(Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png). Urteil per Auge (Bild), Log meldet nur, dass alles lief.
Aufruf: Tools/run_check.sh Tools/check_river_pie.py ASH-RIVERPIE"""
import math
import unreal

TAG = "ASH-RIVERPIE"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "err": None}


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(ws[0], PC) if p.is_locally_controlled()][0], ws[0]


def place():
    p, w = host()
    x, y = 545.0, 185.0                        # Ostufer neben der Brücke
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x * 100, y * 100, 60000), unreal.Vector(x * 100, y * 100, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z + 400
    p.set_actor_location(unreal.Vector(x * 100, y * 100, z), False, True)
    yaw = math.degrees(math.atan2(110 - 185, 470 - 545))   # flussabwärts Richtung Südwest
    p.get_controller().set_control_rotation(unreal.Rotator(0, -15, yaw))
    print(f"{TAG} Spieler am Ufer, Blick {yaw:.0f} Grad")


def shot():
    _, w = host()
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900")
    print(f"{TAG} Bild angefordert")


STEPS = [(6.0, place), (10.0, shot), (12.0, None)]


def tick(dt):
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
            print(f"{TAG} FAILED ({st['err']})" if st["err"] else f"{TAG} PASSED (Bild ansehen)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        st["err"] = f"Ausnahme: {e}"
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
