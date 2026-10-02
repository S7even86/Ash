# Bilder-Spike Nachthimmel (02.10.2026, S7even: "die Nacht soll wie Nacht aussehen, paar Sterne … etwas ohne Fackel
# sehen"): Wie sieht Dynamic Volumetric Sky (DVS, schon in Ash unter Vendor/) nachts aus? Auf der Beispielkarte des
# Pakets (DVSExampleMap) je Uhrzeit ein Play, Fotos zum Himmel und zum Boden. Die Uhrzeit wird VOR jedem Play am
# Himmels-Actor der Karte eingestellt (CurrentTime, Zeit angehalten); im Editor-Viewport zeigt DVS nichts (baut den Himmel
# erst im Spiel). Am Ende lädt das Skript L_AshTests OHNE die Beispielkarte zu speichern.
# Achtung: Der Movie-Render-Actor des Pakets kompiliert ohne Plugin nicht → jedes Play fragt danach in einem Dialog
# ("Blueprint Asset Compilation Error"), bis der Editor neu startet. Tools/run_dvs_night.sh bestätigt ihn.
import unreal

MAP = "/Game/Vendor/DynamicVolumetricSky/Maps/DVSExampleMap"
import json
# Szenen aus Tools/spike_dvs_scenes.json: [[Stunde, Minute, Name, {DVS-Variable: Wert, …}], …] (Werte vor dem Play gesetzt)
# oder {"map": "...", "valley": true, "pos": [x, y, z], "yaw": 0, "scenes": [...]}: DVS probeweise in eine eigene Karte setzen und
# deren MGE-Himmel (Sonne, Himmelslicht, Atmosphäre, Wolken, Höhennebel) nur ausblenden – nichts wird gespeichert.
CONF = json.load(open("G:/Game/Tools/spike_dvs_scenes.json", encoding="utf-8"))
if isinstance(CONF, list):
    CONF = {"scenes": CONF}
MAP = CONF.get("map", MAP)
SCENES = [tuple(s) + ({},) * (4 - len(s)) for s in CONF["scenes"]]
READ = ["Coverage", "CoverageTarget", "CurrentWeatherOnDisplay", "RainAmount", "Precipitation", "Humidity", "CurrentTime", "SunHeight"]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DVSNIGHT: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("ASH-DVSNIGHT: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
st = {"i": 0, "t": 0.0, "phase": "set"}
if CONF.get("valley"):
    for x in eas.get_all_level_actors():
        cn = x.get_class().get_name()
        if cn in ("DirectionalLight", "SkyLight", "SkyAtmosphere", "VolumetricCloud", "ExponentialHeightFog"):
            for c in x.get_components_by_class(unreal.SceneComponent):
                c.set_visibility(False, True)
            print("ASH-DVSNIGHT ausgeblendet", x.get_actor_label())
        if cn.startswith("BP_TimeOfDay") and not CONF.get("keep_tod"):   # MGE-Tageszeit (stellt sonst Belichtung und Licht für den MGE-Himmel)
            print("ASH-DVSNIGHT entfernt (nur Probe)", x.get_actor_label())
            eas.destroy_actor(x)
            continue
        if isinstance(x, unreal.PostProcessVolume):
            mode = CONF.get("ppv", "auto")   # keep = MGE-Belichtung lassen, off = Volumen aus, auto = Automatik, {min,max} = EV-Grenzen
            ps = x.settings
            if mode == "off":
                x.set_editor_property("blend_weight", 0.0)
            elif mode != "keep":
                ps.override_auto_exposure_method = False
                ps.override_auto_exposure_bias = False
                if isinstance(mode, dict) and "lx_high" in mode:   # Local Exposure: helle Bereiche (Himmel) zusammendrücken
                    ps.override_local_exposure_highlight_contrast_scale = True
                    ps.local_exposure_highlight_contrast_scale = float(mode["lx_high"])
                    ps.override_local_exposure_shadow_contrast_scale = True
                    ps.local_exposure_shadow_contrast_scale = float(mode.get("lx_shadow", 1.0))
                if isinstance(mode, dict) and "min" in mode:
                    ps.override_auto_exposure_min_brightness = True
                    ps.auto_exposure_min_brightness = float(mode["min"])
                    ps.override_auto_exposure_max_brightness = True
                    ps.auto_exposure_max_brightness = float(mode["max"])
                x.settings = ps
            print("ASH-DVSNIGHT Belichtung", mode, x.get_actor_label())
    if not any("DynamicVolumetricSky" in x.get_class().get_name() for x in eas.get_all_level_actors()):
        cls = unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky").generated_class()
        dvs = eas.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
        try:
            dvs.set_editor_property("is_spatially_loaded", False)   # World Partition: immer geladen, auch im Play
        except Exception as e:
            print("ASH-DVSNIGHT spatially loaded:", e)
        print("ASH-DVSNIGHT DVS gesetzt", dvs.get_editor_property("is_spatially_loaded"))
    dvs = next(x for x in eas.get_all_level_actors() if "DynamicVolumetricSky" in x.get_class().get_name())
    for k, v in CONF.get("dvs", {}).items():   # Werte am Probe-DVS, z. B. SunIntensityMultiplier
        dvs.set_editor_property(k, v)
    import re
    for prop, key in (("ExposurePerPeriod", "exposure"), ("BloomPerPeriod", "bloom")):   # {"Night": {"MinEV100": 5}} je Tageszeit
        if not CONF.get(key):
            continue
        new_map = {}
        for period, struct in dvs.get_editor_property(prop).items():
            txt = struct.export_text()
            for field, val in {**CONF[key].get("*", {}), **CONF[key].get(str(period), {})}.items():
                txt = re.sub(rf"({field}_\d+_[0-9A-F]+=)[-0-9.]+", rf"\g<1>{float(val):.6f}", txt)
            struct.import_text(txt)
            new_map[period] = struct
        dvs.set_editor_property(prop, new_map)
        print("ASH-DVSNIGHT", prop, {str(k): v.export_text()[:70] for k, v in dvs.get_editor_property(prop).items()})


def sky():
    return next(a for a in eas.get_all_level_actors() if "DynamicVolumetricSky" in a.get_class().get_name())


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return ws[0], unreal.GameplayStatics.get_player_controller(ws[0], 0)


def shot(label):
    hh, mm, name = SCENES[st["i"]][:3]
    pie_sky = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(host()[0], unreal.Actor) if "DynamicVolumetricSky" in x.get_class().get_name()), None)
    if pie_sky and label == "Himmel":
        vals = {}
        for k in READ:
            try:
                v = pie_sky.get_editor_property(k)
                vals[k] = round(v, 3) if isinstance(v, float) else str(v)
            except Exception:
                pass
        print("ASH-DVSNIGHT werte", vals)
    print(f"ASH-DVSNIGHT shot {st['i']:02d} {name} {hh}{mm:02d} {label}")
    unreal.SystemLibrary.execute_console_command(host()[0], "HighResShot 1600x900")


def tick(dt):
    st["t"] += dt
    try:
        if st["phase"] == "set":
            if st["i"] >= len(SCENES):
                unreal.unregister_slate_post_tick_callback(h)
                les.load_level("/Game/Ash/Dev/Maps/L_AshTests")   # verwirft die Probe-Änderungen
                print("ASH-DVSNIGHT fertig")
                return
            hh, mm, name, extra = SCENES[st["i"]]
            a = sky()
            for k, v in extra.items():
                a.set_editor_property(k, v)
            a.set_editor_property("DynamicTime", False)
            a.set_editor_property("DynamicWeather", False)
            a.set_editor_property("CurrentTime", hh + mm / 60.0)
            les.editor_request_begin_play()
            st["phase"], st["t"] = "wait", 0.0
        elif st["phase"] == "wait" and st["t"] > 15.0 and unreal.EditorLevelLibrary.get_pie_worlds(False):
            pc = host()[1]
            if CONF.get("pos"):
                pc.get_controlled_pawn().set_actor_location(unreal.Vector(*CONF["pos"]), False, True)
                comps = {k.get_name(): k for k in pc.get_controlled_pawn().get_components_by_class(unreal.ActorComponent)}
                if "AshCameraMode" in comps:
                    comps["AshCameraMode"].call_method("SetFirstPerson", (True, False))
            pc.set_control_rotation(unreal.Rotator(roll=0, pitch=30, yaw=CONF.get("yaw", 90)))
            st["phase"], st["t"] = "shot1", 0.0
        elif st["phase"] == "wait" and st["t"] > 60.0:
            raise RuntimeError("Play startet nicht (Dialog?)")
        elif st["phase"] == "shot1" and st["t"] > 2.5:
            shot("Himmel")
            st["phase"], st["t"] = "turn", 0.0
        elif st["phase"] == "turn" and st["t"] > 1.5:
            host()[1].set_control_rotation(unreal.Rotator(roll=0, pitch=-5, yaw=CONF.get("yaw", 90)))
            st["phase"], st["t"] = "shot2", 0.0
        elif st["phase"] == "shot2" and st["t"] > 2.5:
            shot("Boden")
            st["phase"], st["t"] = "end", 0.0
        elif st["phase"] == "end" and st["t"] > 1.5:
            les.editor_request_end_play()
            st["phase"], st["t"] = "ended", 0.0
        elif st["phase"] == "ended" and st["t"] > 3.0 and not les.is_in_play_in_editor():
            st["i"] += 1
            st["phase"] = "set"
    except Exception as e:
        print("ASH-DVSNIGHT Fehler", e)
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DVSNIGHT gestartet")
