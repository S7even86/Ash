"""Sonnenbahn im Tal (05.10.): Wo steht die Sonne um 6, 9, 12, 15, 18 Uhr? Erwartet (Nordhalbkugel, +X = Norden, +Y = Osten):
morgens Osten, mittags Süden und am höchsten, abends Westen. Play, Uhrzeit über den Wettermanager setzen, 3 s warten, Richtung
des DVS-Sonnenlichts lesen. Ergebnis im Editor-Log (ASH-SUNPATH ... PASSED/FAILED).
Aufruf: Tools/run_check.sh "Tools/check_sun_path.py" ASH-SUNPATH"""
import math
import unreal

TAG = "ASH-SUNPATH"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
MGR = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
DVS = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshDVS").generated_class()
HOURS = [6.5, 9.0, 12.0, 15.0, 17.5]
st = {"t": 0.0, "i": -1, "t0": 0.0, "res": []}


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def sun_dir(w):
    dvs = unreal.GameplayStatics.get_all_actors_of_class(w, DVS)[0]
    sun = next(c for c in dvs.get_components_by_class(unreal.DirectionalLightComponent) if c.get_name() == "Sun")
    f = unreal.MathLibrary.get_forward_vector(sun.get_world_rotation())
    return -f.x, -f.y, -f.z


def tick(dt):
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        unreal.log_warning(f"{TAG} FAILED Fehler {e!r}")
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
            unreal.GameplayStatics.get_all_actors_of_class(world(), MGR)[0].call_method("SetTimeOfDay", (HOURS[0],))
        return
    if st["i"] < len(HOURS) and st["t"] - st["t0"] > 3:
        x, y, z = sun_dir(world())
        az = math.degrees(math.atan2(y, x)) % 360          # 0 = Norden, 90 = Osten, 180 = Süden, 270 = Westen
        st["res"].append((HOURS[st["i"]], az, math.degrees(math.asin(max(-1.0, min(1.0, z))))))
        st["i"] += 1
        st["t0"] = st["t"]
        if st["i"] < len(HOURS):
            unreal.GameplayStatics.get_all_actors_of_class(world(), MGR)[0].call_method("SetTimeOfDay", (HOURS[st["i"]],))
        else:
            les.editor_request_end_play()
    elif st["i"] >= len(HOURS) and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        names = {0: "N", 45: "NO", 90: "O", 135: "SO", 180: "S", 225: "SW", 270: "W", 315: "NW", 360: "N"}
        txt = "; ".join(f"{hh:.1f} h: Richtung {az:.0f} Grad ({names[int((az + 22.5) // 45 * 45) % 360 if int((az + 22.5) // 45 * 45) != 360 else 0]}), Höhe {el:.0f} Grad"
                        for hh, az, el in st["res"])
        unreal.log_warning(f"{TAG} {txt}")
        morning, noon, evening = st["res"][0], st["res"][2], st["res"][-1]
        ok = 45 <= morning[1] <= 135 and 135 <= noon[1] <= 225 and 225 <= evening[1] <= 315 and noon[2] >= max(r[2] for r in st["res"]) - 1
        unreal.log_warning(f"{TAG} {'PASSED' if ok else 'FAILED'} (erwartet: morgens Osten, mittags Süden am höchsten, abends Westen)")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
