# Prüfung Wetter sichtbar (Nacharbeit Paket 6, 01.10.2026), läuft im Editor über Tools/ue_remote.py auf L_AshTests_V2.
# Aufruf: Tools/run_check.sh Tools/check_weather_fx.py ASH-WFXCHECK   (Editor offen, kein Play; startet Play mit 2 Fenstern)
# Geprüft wird in jeder Welt (Host und Mitspieler), dass der Wettermanager die Stärken setzt und der Himmels-Treiber sie
# umsetzt:
#   - Klar: kein Regen, kein Schnee (Spawnraten 0), Regen- und Schnee-Partikel sind angelegt.
#   - Regen (Herbst, 12 Uhr, 12 °C): Regenstärke steigt, Schnee bleibt 0; Regen-Spawnrate > 0 an der Kamera; der Boden
#     wird nass (Wetness steigt, MPC_SnowandRain.RainAmount folgt); Bildschirmtropfen (ScreenRain) an; Uhr-Zeile "Regen".
#   - Dach: steht die eigene Figur unter dem Testdach (Tag AshTestRoof), sind Regen-Partikel und Tropfen aus (nur Host).
#   - Winter (2 °C) + Regen-Wetter: es schneit statt zu regnen (Schneerate > 0, Regenrate 0), Uhr-Zeile "Schnee",
#     Schnee legt sich (SnowCover und MPC SnowAmount steigen), die Nässe wird vom Schnee verdeckt (RainAmount sinkt).
#   - Sommer + klar: kein Niederschlag mehr, liegender Schnee schmilzt (SnowCover sinkt).
#   - Konsole: "ke * SetSeasonIndex 3" stellt den Winter ein.
# Der Test speichert nichts; am Ende Herbst, klar, 12 Uhr.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver"
MPC = "/Game/Vendor/DynamicVolumetricSky/Materials/MaterialFunctions/MPC_SnowandRain"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-WFXCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-WFXCHECK: ungespeicherte Karten-Änderungen ({dirty}) – erst speichern oder verwerfen")
    les.load_level(MAP)
mgr_cls = unreal.load_asset(MANAGER).generated_class()
drv_cls = unreal.load_asset(DRIVER).generated_class()
mpc = unreal.load_asset(MPC)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}, "home": None}


def err(text):
    st["errs"].append(text)


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def mgr(w):
    return unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)


def drv(w):
    return unreal.GameplayStatics.get_actor_of_class(w, drv_cls)


def host_pawn():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()


def read(w):
    m, d = mgr(w), drv(w)
    pp = d.get_component_by_class(unreal.PostProcessComponent)
    return {"rain": round(m.get_editor_property("RainBlend"), 2), "snow": round(m.get_editor_property("SnowBlend"), 2),
            "rain_rate": round(d.get_editor_property("RainRate")), "snow_rate": round(d.get_editor_property("SnowRate")),
            "wet": round(d.get_editor_property("Wetness"), 3), "cover": round(d.get_editor_property("SnowCover"), 3),
            "covered": d.get_editor_property("Covered"), "pp": round(pp.blend_weight, 2) if pp else None,
            "fx": bool(d.get_editor_property("RainFX")) and bool(d.get_editor_property("SnowFX")),
            "mpc_rain": round(unreal.MaterialLibrary.get_scalar_parameter_value(w, mpc, "RainAmount"), 3),
            "mpc_snow": round(unreal.MaterialLibrary.get_scalar_parameter_value(w, mpc, "SnowAmount"), 3),
            "clock": m.call_method("GetClockText")}


def snap(name):
    def f(_):
        st["m"][name] = [read(w) for w in worlds()]
        print(f"ASH-WFXCHECK {name}: {st['m'][name]}")
    return f


def host_call(fn, *args):
    return lambda _: mgr(worlds()[0]).call_method(fn, tuple(args))


def start(_):
    ws = worlds()
    if len(ws) < 2:
        err(f"nur {len(ws)} Welt(en) – Play mit 2 Spielern erwartet")
    for i, w in enumerate(ws):
        if not mgr(w) or not drv(w):
            err(f"Welt {i + 1}: Wettermanager oder Himmels-Treiber fehlt")
    if st["errs"]:
        raise RuntimeError("Grundaufbau fehlt")
    st["home"] = host_pawn().get_actor_location()
    m = mgr(ws[0])
    m.call_method("SetSeasonIndex", (2,))
    m.call_method("SetTimeOfDay", (12.0,))
    m.call_method("SetWeather", (tag("Ash.Weather.Clear"),))


def check_clear(_):
    for i, r in enumerate(st["m"]["klar"]):
        if r["rain_rate"] or r["snow_rate"] or r["rain"] > 0.05 or r["snow"] > 0.05:
            err(f"Welt {i + 1} klar: Niederschlag {r}")
        if not r["fx"]:
            err(f"Welt {i + 1}: Regen-/Schnee-Partikel nicht angelegt")


def check_rain(_):
    for i, r in enumerate(st["m"]["Regen"]):
        if r["rain"] < 0.5 or r["snow"] > 0.05:
            err(f"Welt {i + 1} Regen: Stärke Regen {r['rain']}, Schnee {r['snow']}; erwartet ≥ 0,5 / 0")
        if r["rain_rate"] < 5000 and not r["covered"]:
            err(f"Welt {i + 1} Regen: Spawnrate {r['rain_rate']} im Freien; erwartet > 5000")
        if r["wet"] < 0.08 or abs(r["mpc_rain"] - r["wet"] * (1 - r["cover"])) > 0.03:
            err(f"Welt {i + 1} Regen: Nässe {r['wet']}, MPC RainAmount {r['mpc_rain']}; erwartet steigend und gleich")
        if not r["covered"] and (r["pp"] or 0) < 0.5:
            err(f"Welt {i + 1} Regen: Bildschirmtropfen-Gewicht {r['pp']}; erwartet ≥ 0,5")
        if "regen" not in r["clock"].lower():   # Regen, Nieselregen, Starkregen (Regenstärke, Wetter Schritt 1)
            err(f"Welt {i + 1} Regen: Uhr-Zeile '{r['clock']}' ohne 'Regen'")


def under_roof(_):
    w = worlds()[0]
    roofs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.actor_has_tag("AshTestRoof")]
    if not roofs:
        err("Testdach (Tag AshTestRoof) fehlt auf der Karte")
        return
    loc = roofs[0].get_actor_location()
    host_pawn().set_actor_location(unreal.Vector(loc.x, loc.y, 100.0), False, True)
    st["roof"] = loc


def camera_under_roof(_):
    # Die Schulter-Kamera steht hinter der Figur; das Testdach misst nur 4 × 4 m → Figur so verschieben, dass die
    # Kamera unter der Dachmitte steht (so sieht der Spieler es: Kamera unterm Dach = kein Regen im Bild)
    pawn = host_pawn()
    cam = unreal.GameplayStatics.get_player_controller(worlds()[0], 0).player_camera_manager.get_camera_location()
    off = cam - pawn.get_actor_location()
    loc = st["roof"]
    pawn.set_actor_location(unreal.Vector(loc.x - off.x, loc.y - off.y, 100.0), False, True)


def check_roof(_):
    r = st["m"]["Dach"][0]
    cam = unreal.GameplayStatics.get_player_controller(worlds()[0], 0).player_camera_manager.get_camera_location()
    if not r["covered"] or r["rain_rate"] or r["pp"]:
        err(f"Host unter dem Testdach (Kamera {cam.x:.0f},{cam.y:.0f},{cam.z:.0f}): {r}; erwartet bedeckt, Regenrate 0, Tropfen 0")
    host_pawn().set_actor_location(st["home"], False, True)


def winter(_):
    unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * SetSeasonIndex 3")


def check_snow(_):
    for i, (r, before) in enumerate(zip(st["m"]["Schnee"], st["m"]["Regen"])):
        if r["snow"] < 0.5 or r["rain"] > 0.2:
            err(f"Welt {i + 1} Winter: Stärke Schnee {r['snow']}, Regen {r['rain']}; erwartet Schnee statt Regen")
        if r["snow_rate"] < 3000 and not r["covered"]:
            err(f"Welt {i + 1} Winter: Schnee-Spawnrate {r['snow_rate']}; erwartet > 3000")
        if r["rain_rate"] > 1000:
            err(f"Welt {i + 1} Winter: Regen-Spawnrate {r['rain_rate']}; erwartet ~0")
        if r["cover"] < 0.03 or abs(r["mpc_snow"] - r["cover"]) > 0.02:
            err(f"Welt {i + 1} Winter: Schneedecke {r['cover']}, MPC SnowAmount {r['mpc_snow']}; erwartet steigend und gleich")
        if "Schnee" not in r["clock"]:
            err(f"Welt {i + 1} Winter: Uhr-Zeile '{r['clock']}' ohne 'Schnee'")


def check_melt(_):
    # erst klingt der Schneefall aus (Überblendung), danach schmilzt die Decke: zwei Messungen nach dem Ausklingen
    for i, (r, before) in enumerate(zip(st["m"]["Sommer später"], st["m"]["Sommer"])):
        if r["snow_rate"] > 50 or r["rain_rate"] > 50 or r["snow"] > 0.05:
            err(f"Welt {i + 1} Sommer klar: noch Niederschlag {r}")
        if not r["cover"] < before["cover"]:
            err(f"Welt {i + 1} Sommer: Schneedecke {before['cover']} → {r['cover']}; erwartet schmelzend")


def restore(_):
    m = mgr(worlds()[0])
    m.call_method("SetSeasonIndex", (2,))
    m.call_method("SetWeather", (tag("Ash.Weather.Clear"),))
    m.call_method("SetTimeOfDay", (12.0,))


STEPS = [(25, start), (30, snap("klar")), (30.2, check_clear),
         (30.5, host_call("SetWeather", tag("Ash.Weather.Rain"))), (40, snap("Regen")), (40.2, check_rain),
         (40.5, under_roof), (41.0, camera_under_roof), (42.5, snap("Dach")), (42.7, check_roof),
         (42.5, winter), (54, snap("Schnee")), (54.2, check_snow),
         (54.5, host_call("SetSeasonIndex", 1)), (54.6, host_call("SetWeather", tag("Ash.Weather.Clear"))),
         (68, snap("Sommer")), (76, snap("Sommer später")), (76.2, check_melt), (76.5, restore), (77, None)]


def verdict():
    print("ASH-WFXCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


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
print("ASH-WFXCHECK gestartet")
