# Prüfung UDS-Treiber (Kapitel 12 Aufgabe 1, 27.10.2026), läuft im Editor über Tools/ue_remote.py auf L_AshTests_UDS.
# Aufruf: Tools/run_check.sh Tools/check_weather_uds.py ASH-UDSCHECK   (Editor offen, kein Play; Play mit den Fenstern der
# Host und Mitspieler, danach wie vorher)
# Geprüft wird in jeder Welt (Host und Mitspieler), dass BP_AshSkyDriver_UDS die Werte des Wettermanagers an UDS/UDW gibt:
#   - Klar, 12 Uhr: UDS-Uhrzeit ≈ 1200, UDW Regen ≈ 0, Bewölkung klein.
#   - Regen, 21 Uhr: UDS-Uhrzeit ≈ 2100, UDW Regen und Bewölkung hoch.
#   - Morgennebel: Tag 17 um 8 Uhr Nebel (Tageswürfel), Tag 19 nicht; Abendnebel: Tag 24 um 20:30 ja, Tag 27 nicht; Polarlicht Tag 17 ja, Tag 18 nein.
#   - Schalter „Bildschirmtropfen“: aus → UDW-Bildschirmtropfen aus, an → an (Einstellung ist je Rechner, gilt hier für beide Fenster).
#   - Echte Sonne: Nacht nach Sonnenauf-/-untergang der Jahreszeit, Aufwachen bei Sonnenaufgang, UDS-Monat je Jahreszeit.
# Der Test speichert nichts; am Ende Herbst, klar, 12 Uhr.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"   # 29.10.: V2 hat UDS und Himmel-Treiber (vorher Probekarte L_AshTests_UDS)
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
udw_cls = unreal.load_class(None, "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C")
uds_cls = unreal.load_class(None, "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-UDSCHECK: Play läuft schon")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"ASH-UDSCHECK: erst {MAP} öffnen")
st = {"t": 0.0, "step": 0, "errs": []}
import json
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2})))  # Host + Mitspieler


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host(fn, *args):
    return lambda: unreal.GameplayStatics.get_actor_of_class(worlds()[0], mgr_cls).call_method(fn, tuple(args))


def setup():
    for fn, a in (("SetSeasonIndex", 2), ("SetTimeOfDay", 12.0), ("SetWeather", tag("Ash.Weather.Clear"))):
        host(fn, a)()


def check(name, tod, rain_min, rain_max, cloud_min, cloud_max):
    def run():
        ws = worlds()
        if len(ws) < 2:
            st["errs"].append(f"{name}: nur {len(ws)} Welt(en)")
        for i, w in enumerate(ws):
            udw = unreal.GameplayStatics.get_actor_of_class(w, udw_cls)
            uds = unreal.GameplayStatics.get_actor_of_class(w, uds_cls)
            if not udw or not uds:
                st["errs"].append(f"{name} Welt {i}: UDS/UDW fehlt")
                continue
            s = udw.get_editor_property("Local Weather State")
            t, r, c = uds.get_editor_property("Time of Day"), s.get_editor_property("Rain"), s.get_editor_property("Cloud Coverage")
            print(f"ASH-UDSCHECK {name} Welt {i}: Uhrzeit {t:.0f}, Regen {r:.2f}, Bewölkung {c:.2f}, Nebel {s.get_editor_property('Fog'):.2f}")
            if abs(t - tod) > 60:
                st["errs"].append(f"{name} Welt {i}: Uhrzeit {t:.0f} statt ~{tod}")
            if not rain_min <= r <= rain_max:
                st["errs"].append(f"{name} Welt {i}: Regen {r:.2f} nicht in {rain_min}–{rain_max}")
            if not cloud_min <= c <= cloud_max:
                st["errs"].append(f"{name} Welt {i}: Bewölkung {c:.2f} nicht in {cloud_min}–{cloud_max}")
    return run


def sun():
    # Echte Sonne (S7even 27.10.): Nacht und Aufwachen nach Sonnenauf- und -untergang der Jahreszeit, UDS-Monat dazu
    m = unreal.GameplayStatics.get_actor_of_class(worlds()[0], mgr_cls)
    for season, month, hour, night in ((2, 10, 7.0, True), (2, 10, 8.0, False), (2, 10, 18.5, False), (2, 10, 19.3, True),
                                       (1, 7, 21.0, False), (1, 7, 22.3, True), (3, 1, 7.5, True), (3, 1, 8.5, False), (3, 1, 17.5, True)):
        m.call_method("SetSeasonIndex", (season,))
        m.call_method("SetTimeOfDay", (hour,))
        got = m.call_method("IsNight")
        print(f"ASH-UDSCHECK Sonne Jahreszeit {season} {hour:.1f} Uhr: Nacht {got}")
        if bool(got) != night:
            st["errs"].append(f"Jahreszeit {season} {hour} Uhr: Nacht {got}, erwartet {night}")
    m.call_method("SetSeasonIndex", (2,))
    m.call_method("SetTimeOfDay", (23.0,))
    m.call_method("SkipToMorning")
    t = m.get_editor_property("TimeOfDay")
    print(f"ASH-UDSCHECK Aufwachen Herbst: {t:.2f} Uhr")
    if abs(t - 7.69) > 0.05:
        st["errs"].append(f"Aufwachen {t:.2f} statt 7,69")
    m.call_method("SetSeasonIndex", (1,))


def month(expected):
    def run():
        for i, w in enumerate(worlds()):
            uds = unreal.GameplayStatics.get_actor_of_class(w, uds_cls)
            got = uds.get_editor_property("Month")
            print(f"ASH-UDSCHECK Monat Welt {i}: {got}")
            if got != expected:
                st["errs"].append(f"Welt {i}: Monat {got}, erwartet {expected}")
    return run


def rate_start(label, hour):
    # Uhr-Tempo messen (H5: in der Daemmerung langsamer, TwilightSlowdown): Uhrzeit setzen, Spiel- und Uhrzeit merken
    def run():
        m = unreal.GameplayStatics.get_actor_of_class(worlds()[0], mgr_cls)
        m.call_method("SetSeasonIndex", (2,))
        m.call_method("SetTimeOfDay", (hour,))
        st[label] = (unreal.GameplayStatics.get_time_seconds(worlds()[0]), hour)
    return run


def rate_end(label):
    def run():
        w = worlds()[0]
        m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
        t0, h0 = st[label]
        st[label] = (m.get_editor_property("TimeOfDay") - h0) / max(unreal.GameplayStatics.get_time_seconds(w) - t0, 0.01)
        print(f"ASH-UDSCHECK Uhr-Tempo {label}: {st[label] * 3600:.1f} Spielminuten je echte Minute / 60")
    return run


def rate_check():
    ratio = st["Tag"] / max(st["Dämmerung"], 1e-6)
    print(f"ASH-UDSCHECK Dämmerung langsamer um Faktor {ratio:.2f}")
    if abs(ratio - 1.35) > 0.1:
        st["errs"].append(f"Dämmerung Faktor {ratio:.2f} statt 1,35")


def aurora(day, expected):
    # Polarlicht (H8): Nacht des Tages 17 ist eine Polarlicht-Nacht, die des Tages 18 nicht – auf allen Rechnern gleich
    def run():
        for i, w in enumerate(worlds()):
            got = unreal.GameplayStatics.get_actor_of_class(w, uds_cls).get_editor_property("Aurora Intensity")
            print(f"ASH-UDSCHECK Polarlicht Tag {day} Welt {i}: {got:.2f}")
            if abs(got - expected) > 0.01:
                st["errs"].append(f"Polarlicht Tag {day} Welt {i}: {got:.2f} statt {expected}")
    return run


def set_day(day):
    def run():
        m = unreal.GameplayStatics.get_actor_of_class(worlds()[0], mgr_cls)
        # DayCount ist auf Instanzen nicht setzbar: Tage ueber "Schlafen bis zum Morgen" vorspulen (von 23 Uhr: +1 Tag)
        for _ in range(60):
            if m.get_editor_property("DayCount") >= day:
                break
            m.call_method("SetTimeOfDay", (23.0,))
            m.call_method("SkipToMorning")
        if m.get_editor_property("DayCount") != day:
            st["errs"].append(f"Tag {day} nicht erreicht (steht auf {m.get_editor_property('DayCount')})")
        m.call_method("SetWeather", (tag("Ash.Weather.Clear"),))
        m.call_method("SetSeasonIndex", (2,))
        m.call_method("SetTimeOfDay", (22.0,))
    return run


def at_time(hour):
    return lambda: unreal.GameplayStatics.get_actor_of_class(worlds()[0], mgr_cls).call_method("SetTimeOfDay", (hour,))


def fog_check(label, lo, hi):
    # Morgennebel (Aufgabe 3): UDW-Nebel aller Rechner im erwarteten Bereich
    def run():
        for i, w in enumerate(worlds()):
            f = unreal.GameplayStatics.get_actor_of_class(w, udw_cls).get_editor_property("Local Weather State").get_editor_property("Fog")
            print(f"ASH-UDSCHECK Morgennebel {label} Welt {i}: Nebel {f:.2f}")
            if not lo <= f <= hi:
                st["errs"].append(f"Morgennebel {label} Welt {i}: Nebel {f:.2f} nicht in {lo}–{hi}")
    return run


BFLS = unreal.load_asset("/Game/Ash/Core/BFL_AshSettings").generated_class()


def drops_set(on):
    # Grafik-Einstellung „Bildschirmtropfen“ (Slot AshSettings, wie die Menüzeile) – am Ende wieder an
    return lambda: unreal.get_default_object(BFLS).call_method("SetAshValue", (unreal.Name("set_drops"), 1.0 if on else 0.0, worlds()[0]))


def drops_check(expected):
    def run():
        for i, w in enumerate(worlds()):
            got = unreal.GameplayStatics.get_actor_of_class(w, udw_cls).get_editor_property("Enable Screen Droplets")
            print(f"ASH-UDSCHECK Bildschirmtropfen Welt {i}: {got}")
            if bool(got) != expected:
                st["errs"].append(f"Bildschirmtropfen Welt {i}: {got}, erwartet {expected}")
    return run


STEPS = [(4, setup), (20, check("klar", 1200, 0.0, 0.5, 0.0, 2.0)), (20.2, month(10)),
         (20.5, host("SetWeather", tag("Ash.Weather.Rain"))), (20.6, host("SetTimeOfDay", 21.0)),
         (45, check("Regen", 2100, 3.0, 10.0, 5.0, 10.0)), (45.5, sun), (48, month(7)),
         (48.5, rate_start("Tag", 12.0)), (52.5, rate_end("Tag")), (53, rate_start("Dämmerung", 18.4)), (57, rate_end("Dämmerung")),
         (57.2, rate_check), (57.5, set_day(17)), (75, aurora(17, 1.0)),
         (75.2, at_time(8.0)), (79, fog_check("Tag 17, 8 Uhr", 3.5, 5.0)),
         (79.5, set_day(18)), (82, aurora(18, 0.0)),
         (82.5, set_day(19)), (82.6, at_time(8.0)), (86.5, fog_check("Tag 19, 8 Uhr (kein Nebeltag)", 0.0, 1.0)),
         (87, set_day(24)), (87.1, at_time(20.5)), (91, fog_check("Abend Tag 24, 20:30", 4.0, 5.5)),
         (91.5, set_day(27)), (91.6, at_time(20.5)), (95.5, fog_check("Abend Tag 27, 20:30 (kein Nebelabend)", 0.0, 1.0)),
         (96, drops_set(False)), (98, drops_check(False)), (98.5, drops_set(True)), (100.5, drops_check(True)),
         (101, setup), (101.5, None)]


def verdict():
    print("ASH-UDSCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


def tick(dt):
    # Prüf-Uhr = Spielzeit des Servers (Editor im Hintergrund läuft langsam, Muster Tools/check_weather_fx.py)
    pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    st["t"] = unreal.GameplayStatics.get_time_seconds(pw[0]) if pw else 0.0
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
        return
    try:
        t, fn = STEPS[st["step"]]
        if st["t"] < t:
            return
        st["step"] += 1
        if fn:
            fn()
        else:
            verdict()
            les.editor_request_end_play()
    except Exception as e:
        st["errs"].append(f"Ausnahme in Schritt {st['step']}: {e}")
        verdict()
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-UDSCHECK gestartet")
