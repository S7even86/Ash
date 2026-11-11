# Prüfung Wetter Schritt 1 (03.10.2026, Plan docs/superpowers/plans/2026-10-03-wetter-schritt-1.md).
# Aufruf: Tools/run_check.sh Tools/check_weather_control.py ASH-WCTRLCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-WCTRLCHECK"
errs = []
mgr_bp = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager")
cdo = unreal.get_default_object(mgr_bp.generated_class())


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def tag_name(t):
    return t.export_text().split('"')[1] if '"' in t.export_text() else ""


def prop(name):
    try:
        return cdo.get_editor_property(name)
    except Exception:
        err(f"Variable {name} fehlt am Wettermanager")
        return None


states = [tag_name(t) for t in prop("WeatherStates") or []]
N = len(states)
print(f"{TAG} Zustände {states}")
if states[:4] != ["Ash.Weather.Clear", "Ash.Weather.Fog", "Ash.Weather.Rain", "Ash.Weather.Overcast"]:
    err(f"Zustände {states}, erwartet klar, Nebel, Regen, bewölkt (Plätze 0–3)")
for name in ("WeatherWeights", "WeatherTempMods", "WeatherMinMinutes", "WeatherMaxMinutes", "WeatherFogAdd",
             "WeatherOvercast", "WeatherNames", "WeatherGroundFog", "WeatherPrecip"):
    v = prop(name)
    if v is not None and len(v) != N:
        err(f"{name} hat {len(v)} Einträge, erwartet {N}")
tr = list(prop("WeatherTransitions") or [])
tf = list(prop("WeatherTimeFactors") or [])
if len(tr) != 4 * N * N:
    err(f"WeatherTransitions hat {len(tr)} Einträge, erwartet {4 * N * N}")
if len(tf) != 4 * N:
    err(f"WeatherTimeFactors hat {len(tf)} Einträge, erwartet {4 * N}")
if len(tr) == 4 * N * N:
    for s in range(4):
        for a in range(N):
            row = tr[(s * N + a) * N:(s * N + a) * N + N]
            if sum(row) <= 0:
                err(f"Jahreszeit {s}, von {states[a]}: Zeile ohne Gewicht")
        if tr[(s * N + 0) * N + 2] != 0.0:
            err(f"Jahreszeit {s}: klar → Regen direkt ({tr[(s * N) * N + 2]}), erwartet 0 (Regen nur über bewölkt/Nebel)")
if prop("DayLengthMinutes") != 60.0:
    err(f"DayLengthMinutes {prop('DayLengthMinutes')}, erwartet 60")
for name, want in (("RainStrengthMin", 0.2), ("RainStrengthMax", 1.0), ("DrizzleBelow", 0.4), ("HeavyAbove", 0.75)):
    if prop(name) is not None and abs(prop(name) - want) > 1e-6:
        err(f"{name} {prop(name)}, erwartet {want}")


# Review-Fokus 1: alter Spielstand ohne „PrecipStrength“ – ESRPG meldet „nicht gefunden“, LoadData_BPI nimmt dann 1,0
# (select okStrength strength 1.0). Gegenprobe mit Eintrag. Versteckter Welt-Parameter steht je nach Kompilier-Stand
# vorn oder hinten (wie check_lumen_option.py).
def save_float(entries, name):
    lib = unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_SaveLibrary").generated_class())
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    try:
        return lib.call_method("GetFormattedVariableFloatValue", (entries, name, w))
    except TypeError:
        return lib.call_method("GetFormattedVariableFloatValue", (w, entries, name))


old_save = save_float(["TimeOfDay_/_12.0", "DayCount_/_3", "WeatherIndex_/_2", "WeatherSecondsLeft_/_300.0"], "PrecipStrength")
new_save = save_float(["WeatherIndex_/_2", "PrecipStrength_/_0.3"], "PrecipStrength")
old_save, new_save = tuple(old_save)[-2:], tuple(new_save)[-2:]   # Rückgabe: (Liste, Success, Value)
print(f"{TAG} Spielstand ohne Stärke: gefunden={old_save[0]}, mit Stärke 0,3: gefunden={new_save[0]} Wert {new_save[1]:.2f}")
if old_save[0]:
    err(f"alter Spielstand ohne PrecipStrength meldet gefunden ({old_save}) – LoadData_BPI würde nicht 1,0 nehmen")
if not new_save[0] or abs(new_save[1] - 0.3) > 1e-4:
    err(f"Spielstand mit PrecipStrength 0,3 liefert {new_save}")

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mgr_cls = mgr_bp.generated_class()
st = {"t": 0.0, "i": 0}


def tagv(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def manager():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return unreal.GameplayStatics.get_actor_of_class(ws[0], mgr_cls)


def counts(start, hour, n=300):
    m = manager()
    m.call_method("SetTimeOfDay", (hour,))
    c = {}
    for _ in range(n):
        m.call_method("SetWeather", (tagv(start),))   # nie set_editor_property an Play-Actors (Global Constraints)
        m.call_method("PickNextWeather")
        k = tag_name(m.get_editor_property("WeatherState")).split(".")[-1]
        c[k] = c.get(k, 0) + 1
    return c


def sequences():
    c = counts("Ash.Weather.Clear", 13.0)
    print(f"{TAG} Herbst 13 Uhr, von klar: {c}")
    if c.get("Rain", 0) != 0:
        err(f"klar → Regen direkt {c.get('Rain')}×, erwartet 0")
    if c.get("Overcast", 0) < 60:
        err(f"klar → bewölkt nur {c.get('Overcast', 0)}× von 300, erwartet um 120")
    c = counts("Ash.Weather.Overcast", 13.0)
    print(f"{TAG} Herbst 13 Uhr, von bewölkt: {c}")
    if c.get("Rain", 0) < 80:
        err(f"bewölkt → Regen nur {c.get('Rain', 0)}× von 300, erwartet um 135")
    morning = counts("Ash.Weather.Clear", 7.0).get("Fog", 0)
    noon = counts("Ash.Weather.Clear", 13.0).get("Fog", 0)
    print(f"{TAG} Nebel aus klar: 7 Uhr {morning}×, 13 Uhr {noon}×")
    if not morning > noon * 2:
        err(f"Nebel morgens ({morning}) nicht deutlich häufiger als mittags ({noon})")
    # außerhalb der Tabelle: Gewicht 0 statt Absturz/Index −1
    m = manager()
    w1, w2 = m.call_method("TransitionWeight", (99, 0)), m.call_method("TransitionWeight", (0, 99))
    print(f"{TAG} außerhalb der Tabelle: {w1}, {w2}")
    if w1 != 0.0 or w2 != 0.0:
        err(f"TransitionWeight außerhalb der Tabelle {w1}/{w2}, erwartet 0")


def both():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return [unreal.GameplayStatics.get_actor_of_class(w, mgr_cls) for w in ws]


def strength():
    m = manager()
    m.call_method("SetTimeOfDay", (13.0,))
    vals = []
    for _ in range(100):
        m.call_method("SetWeather", (tagv("Ash.Weather.Overcast"),))
        m.call_method("PickNextWeather")
        if tag_name(m.get_editor_property("WeatherState")) == "Ash.Weather.Rain":
            vals.append(m.get_editor_property("PrecipStrength"))
    print(f"{TAG} Regenstärken: {len(vals)} Würfe" + (f", min {min(vals):.2f} max {max(vals):.2f}" if vals else ""))
    if not vals or min(vals) < 0.2 or max(vals) > 1.0 or max(vals) - min(vals) < 0.4:
        err("Regenstärke nicht zufällig zwischen 0,2 und 1,0")
    # Konsole: SetWeatherIndex 2 gibt vollen Regen – auch direkt nach einer schwachen Stärke (Handtests, Review-Fokus 4)
    unreal.SystemLibrary.execute_console_command(m.get_world(), "ke * SetRainStrength 0.3")
    unreal.SystemLibrary.execute_console_command(m.get_world(), "ke * SetWeatherIndex 2")
    if m.get_editor_property("PrecipStrength") != 1.0:
        err(f"SetWeatherIndex 2 nach Stärke 0,3: Stärke {m.get_editor_property('PrecipStrength')}, erwartet 1,0")
    # Spielstand: Stärke wird gespeichert (alter Stand ohne Eintrag lädt mit 1,0 – Prüfung oben ohne Play)
    vars_ = [str(v) for v in m.call_method("GetFormattedVariables_BPI")]
    if not any("PrecipStrength" in v for v in vars_):
        err(f"PrecipStrength fehlt in GetFormattedVariables_BPI {vars_}")


def screen_power(m):
    # Bildschirmtropfen (Handtest 04.10. ws2: bei Nieselregen gleich viele Tropfen): RainPower der Laufzeit-Kopie von
    # MI_RainEffect am Himmels-Treiber – kleiner = mehr Tropfen (Fotovergleich 04.10.: 0,5 viele, 2 kaum, 8 keine)
    # (je Regenstufe ein Bauteil AshScreenRainLight/Medium/Heavy mit eigener Kopie von MI_RainEffect; das eingeblendete zählt)
    drv = m.get_editor_property("SkyDriver")
    for tag in ("AshScreenRainLight", "AshScreenRainMedium", "AshScreenRainHeavy"):
        for c in drv.get_components_by_tag(unreal.PostProcessComponent, tag):
            if c.get_editor_property("blend_weight") > 0.01:
                mi = c.get_editor_property("settings").weighted_blendables.array[0].object
                return unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, "RainPower")
    return None


def full_visible():
    # nach ca. 6 s Überblenden: voller, sichtbarer Regen in beiden Fenstern; danach Nieselregen für den nächsten Schritt
    for m, who in zip(both(), ("Host", "Mitspieler")):
        rain = m.get_editor_property("RainBlend")
        print(f"{TAG} {who}: SetWeatherIndex 2 → RainBlend {rain:.2f}")
        if rain < 0.95:
            err(f"{who}: SetWeatherIndex 2 → RainBlend {rain:.2f}, erwartet ≥ 0,95 (voller Regen)")
    m = manager()
    st["power_full"] = screen_power(m)
    unreal.SystemLibrary.execute_console_command(m.get_world(), "ke * SetRainStrength 0.3")
    st["mod_light"] = m.call_method("GetTemperatureModifier")
    st["text_light"] = m.call_method("GetClockText")


def strength_visible():
    ms = both()
    for m, who in zip(ms, ("Host", "Mitspieler")):
        ps = m.get_editor_property("PrecipStrength")
        rain = m.get_editor_property("RainBlend")
        txt = m.call_method("GetClockText")
        print(f"{TAG} {who}: Stärke {ps:.2f}, RainBlend {rain:.2f}, Anzeige „{txt}“")
        if abs(ps - 0.3) > 0.01:
            err(f"{who}: Stärke {ps}, erwartet 0,3 (repliziert)")
        if abs(rain - 0.3) > 0.05:
            err(f"{who}: RainBlend {rain:.2f}, erwartet ca. 0,3")
        if "Nieselregen" not in txt:
            err(f"{who}: Anzeige „{txt}“, erwartet „Nieselregen“")
    pl = screen_power(manager())
    print(f"{TAG} Bildschirmtropfen RainPower: Starkregen {st.get('power_full')}, Nieselregen {pl}")
    if st.get("power_full") is None or pl is None or pl < st["power_full"] + 1.0:
        err(f"Bildschirmtropfen: Nieselregen nicht deutlich schwächer (RainPower {pl} gegen {st.get('power_full')}, erwartet ≥ +1)")
    # 13 Uhr: kein Nacht-Abzug, also nur Wetter: −6 × (0,5 + 0,5 · 0,3) = −3,9
    if abs(st["mod_light"] - (-3.9)) > 0.05:
        err(f"Temperatur bei Nieselregen {st['mod_light']:.2f}, erwartet −3,9")


def sleep_prep():
    # 20× hintereinander (ohne Zeit dazwischen): 23 Uhr, Regen, Durchschlafen. Ohne Neuwurf altert das Wetter nur um die
    # übersprungenen 7 Stunden (SkipToMorning: Rest − 7 × DayLengthMinutes × 2,5 s) und läuft weiter, solange Rest bleibt.
    m = manager()
    gs = unreal.GameplayStatics.get_game_state(m.get_world())
    aged = 7.0 * cdo.get_editor_property("DayLengthMinutes") * 2.5
    st["kept"], st["times"] = 0, []
    for _ in range(20):
        m.call_method("SetTimeOfDay", (23.0,))
        m.call_method("SetWeather", (tagv("Ash.Weather.Rain"),))
        before = m.get_editor_property("WeatherSecondsLeft")   # lesen ist erlaubt, setzen nicht
        gs.call_method("FinishSkipNight")
        after = m.get_editor_property("WeatherSecondsLeft")
        st["times"].append(m.get_editor_property("TimeOfDay"))
        if before - aged > 0 and abs(after - (before - aged)) < 0.5:
            st["kept"] += 1


def sleep_check():
    m = manager()
    print(f"{TAG} nach dem Schlafen: Uhrzeiten {min(st['times']):.2f}–{max(st['times']):.2f}, Wetter nur gealtert {st['kept']}× von 20")
    if not all(5.9 < t < 6.5 for t in st["times"]):
        err(f"nach dem Schlafen {st['times']} Uhr, erwartet ca. 6")
    if st["kept"] > 0:
        err(f"Wetter nach dem Schlafen {st['kept']}× nicht neu bestimmt (nur gealtert)")

STEPS = [(12.0, sequences), (13.5, strength), (22.0, full_visible), (34.0, strength_visible), (36.0, sleep_prep),
         (38.0, sleep_check), (39.0, None)]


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
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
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


if errs:
    print(f"{TAG} FAILED ({len(errs)} Fehler)")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet")
