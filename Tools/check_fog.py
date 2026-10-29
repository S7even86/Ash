# Prüfung Nebel (02.10.2026, Tools/add_fog.mjs): Play mit 2 Fenstern auf L_AshTests_V2.
# Aufruf: Tools/run_check.sh Tools/check_fog.py ASH-FOGCHECK   (Editor offen, kein Play)
# Geprüft wird in beiden Welten (Host und Mitspieler):
#   - Volumennebel ist an (auch auf der Testkarte, deren Höhennebel ihn aus hatte).
#   - Klar, 13 Uhr: kein Bodennebel (zweite Nebelschicht 0), Schwaden ohne Dichte.
#   - Nebel-Wetter: Bodennebel ≥ 90 % von GroundFogDensity, die Schicht liegt am Boden unter der eigenen Kamera (±1,5 m),
#     WispCount Nebelbänke mit Dichte, alle innerhalb WispRecycle um die Kamera.
#   - Klar, 9 Uhr: Morgennebel genau nach Tageswürfel und Zeitfenster (gleiche Formel wie MorningFogFactor), dünner als
#     Nebel-Wetter; Streuung nach vorn höher als sonst.
#   - Regen, 9 Uhr: kein Morgennebel, nur der leichte Regendunst (WeatherGroundFog[Regen]).
# Speichert nichts; am Ende Wetter klar und 12 Uhr.
import math
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FOGCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-FOGCHECK: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
drv_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class()
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "step": 0, "errs": []}


def err(text):
    st["errs"].append(text)


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def cmd(text):
    return lambda: unreal.SystemLibrary.execute_console_command(worlds()[0], text)


def state(w):
    d = unreal.GameplayStatics.get_actor_of_class(w, drv_cls)
    m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
    fog = unreal.GameplayStatics.get_actor_of_class(w, unreal.ExponentialHeightFog)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    c = fog.component
    sfd = c.get_editor_property("second_fog_data")
    cam = pc.player_camera_manager.get_camera_location()
    wisps = d.get_editor_property("Wisps")
    return {"d": d, "m": m, "vol": c.get_editor_property("enable_volumetric_fog"), "dens": sfd.fog_density,
            "fall": sfd.fog_height_falloff, "z": fog.get_actor_location().z + sfd.fog_height_offset, "cam": cam,
            "scatter": c.get_editor_property("volumetric_fog_scattering_distribution"),
            "wisps": len(wisps), "wisp_dens": [w.get_editor_property("radial_fog_extinction") for w in wisps],
            "wisp_dist": [(w.get_world_location() - cam).length() for w in wisps],
            "morning": d.get_editor_property("MorningAmount"), "day": m.get_editor_property("DayCount"),
            "time": m.get_editor_property("TimeOfDay")}


def tun(d, name):
    return d.get_editor_property(name)


def expected_morning(d, time, day, season_index):
    up = min(max((time - tun(d, "MorningStart")) / max(tun(d, "MorningFullFrom") - tun(d, "MorningStart"), 0.01), 0.0), 1.0)
    down = min(max((tun(d, "MorningEnd") - time) / max(tun(d, "MorningEnd") - tun(d, "MorningFullTo"), 0.01), 0.0), 1.0)
    roll = (math.sin(day * 12.9898 + 0.5) * 43758.547) % 1.0
    strength = 0.6 + 0.4 * ((roll * 91.7) % 1.0)
    seasons = list(tun(d, "MorningSeason"))
    season = seasons[min(max(season_index, 0), len(seasons) - 1)]
    return min(up, down) * (strength if roll < tun(d, "MorningChance") * season else 0.0)


def check(tag, fn):
    def f():
        for i, w in enumerate(worlds()):
            s = state(w)
            who = "Host" if i == 0 else "Mitspieler"
            print(f"ASH-FOGCHECK {tag} {who}: Uhr {s['time']:.2f} Tag {s['day']} | Volumennebel {s['vol']} | Boden {s['dens']:.3f} "
                  f"Abfall {s['fall']:.2f} Höhe {s['z']:.0f} (Kamera {s['cam'].z:.0f}) | Streuung {s['scatter']:.2f} | "
                  f"Morgen {s['morning']:.2f} | Schwaden {s['wisps']} Dichte {max(s['wisp_dens'], default=0):.2f} "
                  f"weitester {max(s['wisp_dist'], default=0):.0f}")
            if not s["vol"]:
                err(f"{tag} {who}: Volumennebel aus")
            fn(tag, who, s)
        unreal.SystemLibrary.execute_console_command(worlds()[0], "HighResShot 1")
    return f


def clear_noon(tag, who, s):
    if s["dens"] > 0.01:
        err(f"{tag} {who}: Bodennebel {s['dens']:.3f}, erwartet 0")
    if max(s["wisp_dens"], default=0) > 0.01:
        err(f"{tag} {who}: Schwaden mit Dichte {max(s['wisp_dens']):.2f}, erwartet 0")


def fog(tag, who, s):
    d = s["d"]
    if s["dens"] < 0.9 * tun(d, "GroundFogDensity"):
        err(f"{tag} {who}: Bodennebel {s['dens']:.3f}, erwartet ≥ {0.9 * tun(d, 'GroundFogDensity'):.2f}")
    feet = s["cam"].z - tun(d, "FogEyeHeight")
    if abs(s["z"] - feet) > 150:
        err(f"{tag} {who}: Nebelschicht bei z {s['z']:.0f}, Boden unter der Kamera {feet:.0f}")
    if s["wisps"] != tun(d, "WispCount"):
        err(f"{tag} {who}: {s['wisps']} Schwaden, erwartet {tun(d, 'WispCount')}")
    if min(s["wisp_dens"], default=0) < 0.9 * tun(d, "WispDensity"):
        err(f"{tag} {who}: Schwaden-Dichte {min(s['wisp_dens'], default=0):.2f}, erwartet {tun(d, 'WispDensity')}")
    if max(s["wisp_dist"], default=0) > tun(d, "WispRecycle") + 500:
        err(f"{tag} {who}: Schwade {max(s['wisp_dist']):.0f} cm entfernt (Grenze {tun(d, 'WispRecycle')})")


def morning(tag, who, s):
    d = s["d"]
    season = s["m"].get_editor_property("Season").export_text()
    season_index = [t.export_text() for t in s["m"].get_editor_property("SeasonStates")].index(season)
    exp = expected_morning(d, s["time"], s["day"], season_index)
    print(f"ASH-FOGCHECK {tag} {who}: Morgennebel erwartet {exp:.2f} (Jahreszeit {season_index})")
    if abs(s["morning"] - exp) > 0.03:
        err(f"{tag} {who}: Morgennebel {s['morning']:.2f}, erwartet {exp:.2f}")
    if abs(s["dens"] - exp * tun(d, "MorningFogDensity")) > 0.02:
        err(f"{tag} {who}: Bodennebel {s['dens']:.3f}, erwartet {exp * tun(d, 'MorningFogDensity'):.3f}")
    if exp > 0.2 and s["scatter"] < tun(d, "FogScatter") + 0.1:
        err(f"{tag} {who}: Streuung {s['scatter']:.2f} – bei Morgennebel erwartet mehr als {tun(d, 'FogScatter') + 0.1:.2f}")
    st["morning_seen"] = st.get("morning_seen", 0.0) + exp


def rain(tag, who, s):
    d = s["d"]
    ground = list(s["m"].get_editor_property("WeatherGroundFog"))[2] * tun(d, "GroundFogDensity")
    if s["morning"] > 0.01:
        err(f"{tag} {who}: Morgennebel {s['morning']:.2f} bei Regen, erwartet 0")
    if abs(s["dens"] - ground) > 0.03:
        err(f"{tag} {who}: Bodennebel {s['dens']:.3f} bei Regen, erwartet {ground:.3f}")


def start():
    if len(worlds()) < 2:
        err("Play mit 2 Spielern erwartet")
    cmd("ke * SetSeasonIndex 2")()
    cmd("ke * SetWeatherIndex 0")()
    cmd("ke * SetTimeOfDay 13")()


STEPS = [(12, start),
         (30, check("klar 13 Uhr", clear_noon)),
         (30.5, cmd("ke * SetWeatherIndex 1")),
         (55, check("Nebel", fog)),
         (55.5, cmd("ke * SetWeatherIndex 0")), (55.6, cmd("ke * SetTimeOfDay 8.5")),
         (80, check("klar 8:30 Uhr", morning)),
         (80.5, cmd("ke * SetTimeOfDay 10.5")),
         (82, check("klar 10:30 Uhr", morning)),
         (82.5, cmd("ke * SetWeatherIndex 2")), (82.6, cmd("ke * SetTimeOfDay 8.5")),
         (107, check("Regen 8:30 Uhr", rain)),
         (107.5, cmd("ke * SetWeatherIndex 0")), (107.6, cmd("ke * SetTimeOfDay 12")),
         (108, None)]


def verdict():
    if st.get("morning_seen", 0.0) < 0.2:
        err("kein Nebeltag erwischt – Morgennebel nicht sichtbar geprüft (Tag/Jahreszeit ändern)")
    print("ASH-FOGCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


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
            fn()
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
print("ASH-FOGCHECK gestartet")
