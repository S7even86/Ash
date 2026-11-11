# Prüfung Paket 6 (Wettermanager), läuft im Editor über Tools/ue_remote.py auf der Testkarte L_AshTests_V2.
# Vorher den Editor in den Vordergrund holen (Tools/editor_foreground.ps1) – im Hintergrund drosselt er die Bildrate.
# Startet Play (so viele Fenster, wie im Editor eingestellt), misst und beendet Play wieder. Ergebnis im Log:
#   "ASH-WEATHERCHECK PASSED" oder "ASH-WEATHERCHECK FAILED: ..."
# Geprüft wird:
#   - Spielklassen: BP_AshGameMode / BP_AshGameState; in jeder Welt (Host und Mitspieler) genau ein BP_AshWeatherManager.
#   - Die Uhr läuft mit 24 h in DayLengthMinutes (40 min) – auf dem Host und beim Mitspieler gleich.
#   - Mitternacht: TimeOfDay springt auf 0 und DayCount zählt einen Tag weiter.
#   - Wetter: SetWeather (Host) kommt beim Mitspieler an; GetTemperatureModifier = Wetter (Regen −6) + Nacht (22–6 Uhr, −8).
#   - SkipToMorning: abends -> 6 Uhr am nächsten Tag (Tag +1), nach Mitternacht -> 6 Uhr am selben Tag; Rückgabe = Stunden.
#   - Konsole (für Tests von Hand, im Fenster des Hosts): "ke * SetTimeOfDay 22" stellt die Uhr, "ke * SetWeatherIndex 2"
#     das Wetter (0 klar, 1 Nebel, 2 Regen). Im Fenster des Mitspielers ändert sich nichts, dort erscheint der Hinweis
#     "Nur im Fenster des Hosts" (steht auch im Log).
#   - Sichtbares (seit 02.10. DVS-Himmel BP_AshDVS, gesteuert von BP_AshSkyDriver_DVS): DVS folgt der Spieluhr, die Sonne
#     steht mittags hoch und hell, morgens flach, um Mitternacht unter dem Horizont und der Mond scheint; bei Nebel steigt die Nebeldichte – in jeder
#     Welt (Host und Mitspieler).
#   - Speichern/Laden: SaveData_BPI in einen ESRPG-Spielstand, Uhr/Tag/Wetter verstellen, LoadData_BPI -> alte Werte.
#     Der Manager hat eine feste negative SaveID (ESRPG zerstört Laufzeit-Actors mit SaveID >= 0 beim Laden und erzeugt
#     sie neu). Play direkt in der Karte lädt und speichert nie – deshalb hier mit einem eigenen Spielstand-Objekt.
#   - ESRPG-Speicherlauf (BP_GameInstance.SaveLevelData, speichert alle Actors der Karte): nimmt den Manager mit, sein
#     Eintrag steht danach im Spielstand, keine rote ESRPG-Fehlermeldung. (Laden über das Hauptmenü: Test von Hand.)
# Der Test speichert nichts; die Werte gelten nur für die Play-Sitzung.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
GAMEMODE = "/Game/Ash/Core/BP_AshGameMode"
GAMESTATE = "/Game/Ash/Core/BP_AshGameState"
SESSION = "/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session"
DVS = unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky").generated_class()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
missing = [p for p in (MANAGER, GAMEMODE, GAMESTATE) if not eal.does_asset_exist(p)]
if missing:
    # kein SystemExit: das Skript läuft im Python des Editors
    raise RuntimeError("ASH-WEATHERCHECK FAILED: Assets fehlen: " + ", ".join(missing))
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-WEATHERCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-WEATHERCHECK: ungespeicherte Karten-Änderungen ({dirty}) – erst speichern oder verwerfen")
    les.load_level(MAP)
mgr_cls = unreal.load_asset(MANAGER).generated_class()
gm_cls = unreal.load_asset(GAMEMODE).generated_class()
gs_cls = unreal.load_asset(GAMESTATE).generated_class()
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}


def child(cls, parent):
    # Nie "child = unreal.MathLibrary.class_is_child_of": eine gebundene unreal-Funktion in einer Variablen, die ein
    # Play-Ende überlebt, beschädigt Pythons Speicherbereinigung im Editor -> Absturz beim nächsten Play-Start
    # (30.09., UE 5.8: CollectGarbage -> PyGC_Collect, Access Violation). Immer direkt über unreal.<Klasse> aufrufen.
    return unreal.MathLibrary.class_is_child_of(cls, parent)


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def tag_name(t):
    return t.export_text().split('"')[1] if '"' in t.export_text() else ""


def worlds():
    """Host-Welt zuerst (die mit GameMode), dann Mitspieler."""
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def managers(w):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w, mgr_cls))


def host():
    return managers(worlds()[0])[0]


def read(w):
    m = managers(w)[0]
    return {"time": m.get_editor_property("TimeOfDay"), "day": m.get_editor_property("DayCount"),
            "weather": tag_name(m.get_editor_property("WeatherState")), "season": tag_name(m.get_editor_property("Season"))}


def err(text):
    st["errs"].append(text)


def classes(_):
    ws = worlds()
    gm = unreal.GameplayStatics.get_game_mode(ws[0])
    if not gm or not child(gm.get_class(), gm_cls):
        err(f"GameMode ist {gm.get_class().get_name() if gm else None}, erwartet BP_AshGameMode")
    for i, w in enumerate(ws):
        gs = unreal.GameplayStatics.get_game_state(w)
        if not gs or not child(gs.get_class(), gs_cls):
            err(f"Welt {i + 1}: GameState ist {gs.get_class().get_name() if gs else None}, erwartet BP_AshGameState")
        if len(managers(w)) != 1:
            err(f"Welt {i + 1}: {len(managers(w))} Wettermanager, erwartet genau 1")
    if st["errs"]:
        raise RuntimeError("Grundaufbau fehlt")
    first = read(ws[0])
    print(f"ASH-WEATHERCHECK Welten: {len(ws)} | Start: {first}")
    if first["weather"] != "Ash.Weather.Clear" or first["season"] != "Ash.Season.Autumn":
        err(f"Startzustand {first['weather']}/{first['season']}, erwartet Ash.Weather.Clear/Ash.Season.Autumn")
    st["day_len"] = host().get_editor_property("DayLengthMinutes")


def set_time(hour):
    return lambda _: host().call_method("SetTimeOfDay", (hour,))


def snap(name):
    def f(_):
        st["m"][name] = (st["t"], [read(w) for w in worlds()])
    return f


def clock(_):
    (t0, a), (t1, b) = st["m"]["clock0"], st["m"]["clock1"]
    want = (t1 - t0) * 24.0 / (st["day_len"] * 60.0)
    for i in range(len(a)):
        got = b[i]["time"] - a[i]["time"]
        print(f"ASH-WEATHERCHECK Uhr Welt {i + 1}: {a[i]['time']:.3f} -> {b[i]['time']:.3f} h in {t1 - t0:.1f} s (erwartet +{want:.3f} h)")
        if abs(got - want) > 0.25 * want:
            err(f"Welt {i + 1}: Uhr lief {got:.3f} h in {t1 - t0:.1f} s, erwartet {want:.3f} h (Tag = {st['day_len']} min)")
    if len(b) > 1 and abs(b[0]["time"] - b[1]["time"]) > 0.05:
        err(f"Uhr beim Mitspieler {b[1]['time']:.3f} h, Host {b[0]['time']:.3f} h (mehr als 3 Spielminuten auseinander)")


def midnight(_):
    (_t0, a), (_t1, b) = st["m"]["mid0"], st["m"]["mid1"]
    day = a[0]["day"]   # Stand des Hosts kurz vor Mitternacht; beim Mitspieler kommt die gestellte Uhr erst nach bis zu 1 s an
    for i in range(len(b)):
        print(f"ASH-WEATHERCHECK Mitternacht Welt {i + 1}: {a[0]['time']:.3f} h Tag {day} -> {b[i]['time']:.3f} h Tag {b[i]['day']}")
        if not (b[i]["time"] < 1.0 and b[i]["day"] == day + 1):
            err(f"Welt {i + 1}: nach Mitternacht {b[i]['time']:.3f} h / Tag {b[i]['day']}, erwartet < 1 h / Tag {day + 1}")


def rain(_):
    host().call_method("SetWeather", (tag("Ash.Weather.Rain"),))
    host().call_method("SetTimeOfDay", (23.0,))


def rain_check(_):
    for i, w in enumerate(worlds()):
        m = managers(w)[0]
        mod, state = m.call_method("GetTemperatureModifier"), tag_name(m.get_editor_property("WeatherState"))
        print(f"ASH-WEATHERCHECK Regen 23 Uhr Welt {i + 1}: Wetter {state}, Temperatur-Modifikator {mod}")
        if state != "Ash.Weather.Rain":
            err(f"Welt {i + 1}: Wetter {state}, erwartet Ash.Weather.Rain")
        if abs(mod - (-14.0)) > 0.01:
            err(f"Welt {i + 1}: GetTemperatureModifier bei Regen um 23 Uhr = {mod}, erwartet -14")
    host().call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    host().call_method("SetTimeOfDay", (12.0,))


def clear_check(_):
    mod = host().call_method("GetTemperatureModifier")
    if abs(mod) > 0.01:
        err(f"GetTemperatureModifier bei klarem Wetter um 12 Uhr = {mod}, erwartet 0")


def skip(start, want_hours, day_plus):
    def f(_):
        m = host()
        m.call_method("SetTimeOfDay", (start,))
        day = m.get_editor_property("DayCount")
        hours = m.call_method("SkipToMorning")
        now, day2 = m.get_editor_property("TimeOfDay"), m.get_editor_property("DayCount")
        print(f"ASH-WEATHERCHECK SkipToMorning ab {start} Uhr: {hours} h übersprungen, jetzt {now:.2f} Uhr, Tag {day} -> {day2}")
        if abs(now - 6.0) > 0.05 or day2 != day + day_plus or abs(hours - want_hours) > 0.05:
            err(f"SkipToMorning ab {start} Uhr: {hours} h, {now:.2f} Uhr, Tag {day}->{day2}; erwartet {want_hours} h, 6 Uhr, Tag +{day_plus}")
    return f


# Nach jedem Stellen der Uhr/des Wetters auf dem Host 2,5 s warten: der Manager meldet einmal je Sekunde an die Mitspieler
def sky(w):
    """Himmel seit 02.10.: DVS (BP_AshDVS) – Uhr, Sonnenhöhe (0 = unter dem Horizont), Sonnen- und Mondlicht."""
    d = unreal.GameplayStatics.get_actor_of_class(w, DVS)
    fog = unreal.GameplayStatics.get_actor_of_class(w, unreal.ExponentialHeightFog)
    lights = {c.get_name(): c.intensity for c in d.get_components_by_class(unreal.DirectionalLightComponent)} if d else {}
    return {"time": d.get_editor_property("CurrentTime") if d else None, "sun_h": d.get_editor_property("SunHeight") if d else None,
            "sun": lights.get("Sun"), "moon": lights.get("Moon"), "fog": fog.component.fog_density if fog else None}


def sky_check(name, hour, sun_min, sun_max, bright):
    """DVS folgt der Spieluhr; Sonnenhöhe zwischen sun_min und sun_max; bright = Sonne leuchtet (sonst Mondlicht)."""
    def f(_):
        for i, w in enumerate(worlds()):
            v = sky(w)
            print(f"ASH-WEATHERCHECK Himmel {name} Welt {i + 1}: {v}")
            if v["time"] is None:
                err(f"Welt {i + 1} {name}: kein DVS-Himmel in der Karte")
                continue
            if abs(v["time"] - hour) > 0.1:
                err(f"Welt {i + 1} {name}: DVS-Uhr {v['time']:.2f}, erwartet {hour}")
            if not (sun_min <= v["sun_h"] <= sun_max):
                err(f"Welt {i + 1} {name}: Sonnenhöhe {v['sun_h']:.2f}, erwartet {sun_min}–{sun_max}")
            if bright and (v["sun"] or 0) < 1000:
                err(f"Welt {i + 1} {name}: Sonne {v['sun']}, erwartet Tageslicht (über 1000 lx)")
            # nachts: Sonne unter dem Horizont (Höhe 0; ihre Stärke blendet DVS weich aus – nach einem Zeitsprung dauert das)
            # und Mondlicht vorhanden
            if not bright and not (v["moon"] or 0) > 0.0:
                err(f"Welt {i + 1} {name}: Mondlicht {v['moon']}, erwartet über 0")
        st["m"]["fog_" + name] = [sky(w)["fog"] for w in worlds()]
    return f


def fog_on(_):
    host().call_method("SetWeather", (tag("Ash.Weather.Fog"),))


def fog_check(_):
    base = st["m"]["fog_Mittag"]
    for i, w in enumerate(worlds()):
        now = sky(w)["fog"]
        print(f"ASH-WEATHERCHECK Nebel Welt {i + 1}: Dichte {base[i]} -> {now}")
        if base[i] is None or now is None or now < base[i] + 0.02:
            err(f"Welt {i + 1}: Nebeldichte {now} nach 8 s Nebel, vorher {base[i]} (erwartet mindestens +0.02)")
    host().call_method("SetWeather", (tag("Ash.Weather.Clear"),))


def save_load(_):
    m = host()
    save = unreal.GameplayStatics.create_save_game_object(unreal.load_asset(SESSION).generated_class())
    ok_id, save_id = m.call_method("GetSaveID_BPI")
    m.call_method("SetTimeOfDay", (17.25,))
    m.call_method("SetWeather", (tag("Ash.Weather.Fog"),))
    day = m.get_editor_property("DayCount")
    saved = m.call_method("SaveData_BPI", (save,))
    m.call_method("SkipToMorning")
    m.call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    loaded = m.call_method("LoadData_BPI", (save,))
    now = read(worlds()[0])
    print(f"ASH-WEATHERCHECK Speichern/Laden: SaveID {save_id}, gespeichert {saved}, geladen {loaded}, danach {now}")
    if not ok_id or save_id >= 0:
        err(f"SaveID {save_id} (ok={ok_id}), erwartet eine feste negative Nummer")
    if not saved or not loaded:
        err(f"SaveData_BPI={saved}, LoadData_BPI={loaded}, erwartet beide True")
    if abs(now["time"] - 17.25) > 0.05 or now["day"] != day or now["weather"] != "Ash.Weather.Fog":
        err(f"nach dem Laden {now}, erwartet 17.25 Uhr, Tag {day}, Ash.Weather.Fog")
    m.call_method("SetWeather", (tag("Ash.Weather.Clear"),))


def console(_):
    w = worlds()[0]
    unreal.SystemLibrary.execute_console_command(w, "ke * SetTimeOfDay 21.5")
    unreal.SystemLibrary.execute_console_command(w, "ke * SetWeatherIndex 2")


def log_lines():
    try:
        with open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_log_dir()) + "Ash.log", encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def console_client(_):
    ws = worlds()
    if len(ws) < 2:
        return
    st["m"]["log_before"] = len(log_lines())
    st["m"]["time_before"] = host().get_editor_property("TimeOfDay")
    unreal.SystemLibrary.execute_console_command(ws[1], "ke * SetTimeOfDay 3")


def console_client_check(_):
    if "log_before" not in st["m"]:
        return
    now = host().get_editor_property("TimeOfDay")
    hint = [l for l in log_lines()[st["m"]["log_before"]:] if "Nur im Fenster des Hosts" in l]
    print(f"ASH-WEATHERCHECK Konsole beim Mitspieler: Uhr {st['m']['time_before']:.2f} -> {now:.2f}, Hinweis {len(hint)}x")
    if abs(now - st["m"]["time_before"]) > 0.05 or not hint:
        err(f"Konsole im Fenster des Mitspielers: Uhr {st['m']['time_before']:.2f} -> {now:.2f}, Hinweis {len(hint)}x; erwartet unveränderte Uhr und den Hinweis")


def console_check(_):
    v = read(worlds()[0])
    print(f"ASH-WEATHERCHECK Konsole: {v}")
    if abs(v["time"] - 21.5) > 0.05 or v["weather"] != "Ash.Weather.Rain":
        err(f"Konsole 'ke * SetTimeOfDay 21.5' / 'ke * SetWeatherIndex 2': {v}, erwartet 21.5 Uhr und Regen")
    host().call_method("SetWeather", (tag("Ash.Weather.Clear"),))


def save_level(_):
    w = worlds()[0]
    m = host()
    m.call_method("SetTimeOfDay", (9.0,))
    session = unreal.GameplayStatics.create_save_game_object(unreal.load_asset(SESSION).generated_class())
    unreal.GameplayStatics.get_game_instance(w).call_method("SaveLevelData", (session,))
    ok, data = session.call_method("GetActorSaveData_BPI", (m.call_method("GetSaveID_BPI")[1],))
    text = data.export_text() if ok else ""
    count = len(managers(w))
    print(f"ASH-WEATHERCHECK ESRPG-Speicherlauf: Eintrag {ok}, Manager danach {count}, Daten {text[-230:]}")
    if not ok or "TimeOfDay_/_9" not in text or "BP_AshWeatherManager" not in text or count != 1:
        err(f"ESRPG-Speicherlauf: Eintrag {ok}, Manager {count}, Daten '{text[-200:]}'; erwartet Eintrag mit TimeOfDay 9 und genau 1 Manager")


STEPS = [(12, classes), (12.5, set_time(10.0)), (15, snap("clock0")), (21, snap("clock1")), (21.1, clock),
         (21.5, set_time(23.995)), (21.6, snap("mid0")), (25, snap("mid1")), (25.1, midnight),
         (25.5, rain), (28, rain_check), (28.5, clear_check),
         (29, skip(23.0, 7.0, 1)), (29.5, skip(2.0, 4.0, 0)),
         (30, save_load), (30.2, save_level), (30.3, console), (30.45, console_check), (30.5, console_client), (31.5, console_client_check),
         (30.5, set_time(12.0)), (33, sky_check("Mittag", 12.0, 0.5, 1.0, True)),
         (33.5, set_time(7.0)), (36, sky_check("Morgen", 7.0, 0.01, 0.4, True)),
         (36.5, set_time(0.0)), (39, sky_check("Mitternacht", 0.0, 0.0, 0.0, False)),
         (39.5, set_time(12.0)), (39.6, fog_on), (48, fog_check),
         (48.5, None)]


def verdict():
    print("ASH-WEATHERCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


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
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    try:
        t, fn = STEPS[st["step"]]
        if st["t"] < t:
            return
        st["step"] += 1
        if fn:
            fn(None)
        else:
            verdict()
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme in Schritt {st['step']}: {e}")
        verdict()
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-WEATHERCHECK gestartet")
