# Prüfung Regen in der Nacht sichtbar (03.10.2026, Befund S7even „Regennacht: Regen kaum zu sehen“).
# Der Regen (M_AshRain, beleuchtet) bekommt nachts einen leichten Eigenschimmer über MPC_AshWeather.RainNightGlow,
# den BP_AshSkyDriver.ApplyGroundFog nach der Uhrzeit stellt (19–21 Uhr zunehmend, bis 6 Uhr abnehmend).
# Play auf L_AshTests_V2. Geprüft in beiden Fenstern: 13 Uhr → 0; 23 Uhr → RainNightGlow (Stellwert am Treiber).
# Aufruf: Tools/run_check.sh Tools/check_rain_night.py ASH-RAINNIGHTCHECK   (Editor offen, kein Play). Speichert nichts.
import unreal

TAG = "ASH-RAINNIGHTCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
MPC = "/Game/Ash/Systems/Weather/FX/MPC_AshWeather"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
mpc = unreal.load_asset(MPC) if unreal.EditorAssetLibrary.does_asset_exist(MPC) else None
mat = unreal.load_asset("/Game/Ash/Systems/Weather/FX/M_AshRain")
drv_cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class())
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def glow():
    return [unreal.MaterialLibrary.get_scalar_parameter_value(w, mpc, "RainNightGlow") for w in worlds()]


def cmd(text):
    return lambda: unreal.SystemLibrary.execute_console_command(worlds()[0], text)


def check(hour, want_on):
    def f():
        g = glow()
        print(f"{TAG} {hour} Uhr: RainNightGlow {[round(x, 3) for x in g]}")
        want = drv_cdo.get_editor_property("RainNightGlow") if want_on else 0.0
        for who, v in zip(("Host", "Mitspieler"), g):
            if abs(v - want) > 0.01:
                err(f"{who} {hour} Uhr: RainNightGlow {v:.3f}, erwartet {want:.3f}")
    return f


STEPS = [(10.0, cmd("ke * SetWeatherIndex 2")), (10.5, cmd("ke * SetTimeOfDay 13")), (12.0, check(13, False)),
         (12.5, cmd("ke * SetTimeOfDay 23")), (14.0, check(23, True)), (15.0, None)]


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
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


problems = []
if mpc is None:
    problems.append("MPC_AshWeather fehlt")
try:
    drv_cdo.get_editor_property("RainNightGlow")
except Exception:
    problems.append("BP_AshSkyDriver.RainNightGlow fehlt")
if not unreal.MaterialEditingLibrary.get_material_property_input_node(mat, unreal.MaterialProperty.MP_EMISSIVE_COLOR):
    problems.append("M_AshRain hat kein Leuchten (Emissive)")
if problems:
    print(f"{TAG} FAILED ({problems})")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
