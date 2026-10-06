"""Regen- und Schnee-Test im neuen Tal (04.10.): Play, Spieler am Westwald-Rand. 1. Regen Stärke 1 mittags -> nach 14 s
Regen-Überblendung > 0,8, Regen-Partikel laufen (RainRate > 0, nicht überdacht), Bild. 2. Winter + Niederschlag -> Schnee-Überblendung
> 0,8, Bild. Bilder: Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png (Urteil über Nässe/Schnee per Auge).
Aufruf: Tools/run_check.sh Tools/check_valley_rain.py ASH-RAINCHECK   (L_AshValley offen, kein Play)"""
import math
import unreal

TAG = "ASH-RAINCHECK"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: Tal nicht offen")
MANAGER = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
DRIVER = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class()
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "errs": []}


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def one(cls):
    a = list(unreal.GameplayStatics.get_all_actors_of_class(world(), cls))
    return a[0] if a else None


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def place():
    w = world()
    p = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, PC) if a.is_locally_controlled()][0]
    x, y = -150.0, -455.0
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x * 100, y * 100, 60000), unreal.Vector(x * 100, y * 100, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p], unreal.DrawDebugTrace.NONE, True)
    p.set_actor_location(unreal.Vector(x * 100, y * 100, hit.to_tuple()[4].z + 250), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0, pitch=-12, yaw=math.degrees(math.atan2(-700 + 455, 0))))
    m = one(MANAGER)
    m.call_method("SetTimeOfDay", (12.0,))
    m.call_method("SetWeather", (tag("Ash.Weather.Rain"),))
    m.call_method("SetRainStrength", (1.0,))


def measure(name, key):
    def f():
        m, d = one(MANAGER), one(DRIVER)
        rain, snow = m.get_editor_property("RainBlend"), m.get_editor_property("SnowBlend")
        rate, srate, cov = d.get_editor_property("RainRate"), d.get_editor_property("SnowRate"), d.get_editor_property("Covered")
        print(f"{TAG} {name}: Regen {rain:.2f}, Schnee {snow:.2f}, Regen-Partikel {rate:.0f}, Schnee-Partikel {srate:.0f}, überdacht {cov}")
        if key == "rain" and (rain < 0.8 or rate <= 0 or cov):
            err(f"{name}: Regen kommt nicht an (Überblendung {rain:.2f}, Partikel {rate:.0f}, überdacht {cov})")
        if key == "snow" and (snow < 0.8 or srate <= 0):
            err(f"{name}: Schnee kommt nicht an (Überblendung {snow:.2f}, Partikel {srate:.0f})")
        unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1600x900")
    return f


def winter():
    m = one(MANAGER)
    m.call_method("SetSeasonIndex", (3,))
    m.call_method("SetWeather", (tag("Ash.Weather.Rain"),))
    m.call_method("SetRainStrength", (1.0,))


STEPS = [(6.0, place), (20.0, measure("Regen", "rain")), (21.0, winter), (36.0, measure("Winter", "snow")), (38.0, None)]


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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
