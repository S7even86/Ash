# Bilder-Spike Wetter-Look (30.09.2026): Vergleichsfotos "heute" gegen "mit Dynamic Volumetric Sky" im Tal.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/spike_weather_look.py   (Editor offen, kein Play; lädt L_AshValley, startet Play)
# Die Szenen stehen in Tools/spike_weather_scenes.json: [{"name", "time", "weather", "season", "yaw", "pitch", "wait",
#   "extras": {...}}]. Wetter/Uhr/Jahreszeit stellt der Wettermanager; Regen, Nässe, Schnee zeigt dann der Himmels-Treiber.
# extras (nur für die Dauer der Szene, nur im Fenster des Hosts, nichts wird gespeichert):
#   rain: Regen-Partikel (DVS RainNiagaraSystem, Stärke = Spawnrate) an der Kamera + Bildschirmtropfen (MI_RainEffect)
#   snow: Schnee-Partikel (DVS SnowNiagaraSystem, Stärke = Spawnrate)
#   vfog: Volumennebel am Höhennebel an (Wert = Extinktion)
#   falloff: Höhen-Abfall des Nebels (kleiner = Nebel reicht höher)
#   min_ev / max_ev: Grenzen der automatischen Belichtung (EV100) – gegen die zu helle Nacht
#   (02.10., Nebel) fp: Ich-Sicht an/aus; fog2 {density, falloff, above|abs}: zweite Nebelschicht (nur sinnvoll, wenn
#   Tools/add_fog.mjs sie nicht selbst stellt, z. B. GroundFogDensity 0); vscatter, sunvol, valbedo, vemissive, fogcolor:
#   Licht/Farbe des Nebels; cubes: MGE-Nebelwürfel (MI_VolumeFogNoisy) Parameter; ns_fog: Niagara-Nebel im Ring.
#   Jede Szene schreibt die Bodennebel-Werte des Himmels-Treibers ins Log (ASH-LOOK nebel: …).
#   Bogen mit Szenen-Namen: Tools/look_sheet.sh <ausgabe.jpg>
# Fotos: Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png, die Reihenfolge steht im Log (ASH-LOOK shot <name>).
import json
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"   # oder "map" in der ersten Szene (z. B. /Game/Ash/Dev/Maps/L_AshTests)
MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager"
DVS = "/Game/Vendor/DynamicVolumetricSky/"
SCENES = json.load(open("G:/Game/Tools/spike_weather_scenes.json", encoding="utf-8"))
MAP = SCENES[0].get("map", MAP) if SCENES else MAP
WAIT = 7.0  # s je Szene: Regen fällt, Belichtung passt sich an
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-LOOK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-LOOK: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
mgr_cls = unreal.load_asset(MANAGER).generated_class()
rain_sys = unreal.load_asset(DVS + "Particles/RainNiagaraSystem")
snow_sys = unreal.load_asset(DVS + "Particles/SnowNiagaraSystem")
rain_pp = unreal.load_asset(DVS + "Materials/PP/MI_RainEffect")
mpc_rain = unreal.load_asset(DVS + "Materials/MaterialFunctions/MPC_SnowandRain")
st = {"t": 0.0, "next": 12.0, "i": -1, "phase": "set", "added": [], "fog": None}


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    w = ws[0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return w, pc


def tag(name):
    t = unreal.GameplayTag()
    t.import_text(f'(TagName="{name}")')
    return t


def camera(pc):
    return pc.get_controlled_pawn().get_components_by_class(unreal.CameraComponent)[0]


def clear_extras(w, pc):
    for a in st["added"]:
        a.destroy_component(a)
    st["added"] = []
    unreal.MaterialLibrary.set_scalar_parameter_value(w, mpc_rain, "RainAmount", 0.0)
    unreal.MaterialLibrary.set_scalar_parameter_value(w, mpc_rain, "SnowAmount", 0.0)
    if st.get("pp"):
        cam = camera(pc)
        cam.post_process_settings, cam.post_process_blend_weight = st["pp"]
    fog = unreal.GameplayStatics.get_actor_of_class(w, unreal.ExponentialHeightFog)
    if fog and st["fog"]:
        c = fog.component
        c.set_volumetric_fog(st["fog"][0])
        c.set_volumetric_fog_extinction_scale(st["fog"][1])
        c.set_fog_height_falloff(st["fog"][2])
        c.set_volumetric_fog_scattering_distribution(st["fog"][3])
        c.set_fog_inscattering_color(st["fog"][4])
        c.set_volumetric_fog_emissive(st["fog"][5])
        c.set_volumetric_fog_albedo(st["fog"][6])
        c.set_second_fog_density(0.0)
    for lc, v in st.pop("torch", []):
        lc.set_volumetric_scattering_intensity(v)
    if fog and st["fog"] and len(st["fog"]) > 7:
        fog.component.set_volumetric_fog_start_distance(st["fog"][7])
    if st.get("skylum"):
        st["skylum"][0].set_sky_luminance_factor(st["skylum"][1])
        st.pop("skylum")
    if st.get("lx"):
        s2 = st["lx"][0].settings
        s2.local_exposure_highlight_contrast_scale = st["lx"][1]
        st["lx"][0].settings = s2
        st.pop("lx")
    if st.get("sunvol"):
        st["sunvol"][0].set_volumetric_scattering_intensity(st["sunvol"][1])
        st.pop("sunvol")
    for comp, mats in st.get("cubes", []):  # Nebel-Würfel (MGE) zurück auf ihr Material
        for i, m in enumerate(mats):
            comp.set_material(i, m)
    st["cubes"] = []


def change_pp(pc, fill):
    # Bildeffekte an der Kamera der Figur (Python kann im Spiel keine Actors erzeugen); Original wird gemerkt
    cam = camera(pc)
    if not st.get("pp"):
        st["pp"] = (cam.post_process_settings, cam.post_process_blend_weight)
    s = cam.post_process_settings
    fill(s)
    cam.post_process_settings = s
    cam.post_process_blend_weight = 1.0


def apply_extras(w, pc, ex):
    cam = camera(pc)
    for key, sys, param in (("rain", rain_sys, "RainSpawnRate"), ("snow", snow_sys, "SnowSpawnRate")):
        if key in ex:
            comp = unreal.NiagaraFunctionLibrary.spawn_system_attached(
                sys, cam, "None", unreal.Vector(0, 0, 0), unreal.Rotator(), unreal.AttachLocation.KEEP_RELATIVE_OFFSET, False)
            comp.set_variable_float(param, float(ex[key]))
            st["added"].append(comp)
    if "sys_at" in ex:  # Fehlersuche: beliebiges Niagara-System 3 m vor der Kamera
        cm = pc.player_camera_manager
        loc = cm.get_camera_location() + cm.get_camera_rotation().get_forward_vector() * 300.0
        comp = unreal.NiagaraFunctionLibrary.spawn_system_at_location(
            w, unreal.load_asset(ex["sys_at"]), loc, unreal.Rotator(), unreal.Vector(1, 1, 1), False)
        for k, v in ex.get("floats", {}).items():
            comp.set_variable_float(k, float(v))
        for k, v in ex.get("vecs", {}).items():
            comp.set_variable_vec3(k, unreal.Vector(*v))
        st["added"].append(comp)
    if "rain_at" in ex:  # Fehlersuche: frei in die Welt vor die Kamera statt an die Kamera gehängt
        loc = pc.player_camera_manager.get_camera_location() + unreal.Vector(0, 0, 300)
        comp = unreal.NiagaraFunctionLibrary.spawn_system_at_location(w, rain_sys, loc, unreal.Rotator(), unreal.Vector(1, 1, 1), False)
        comp.set_variable_float("RainSpawnRate", float(ex["rain_at"]))
        st["added"].append(comp)
        print("ASH-LOOK debug spawned", comp.get_path_name())
    for k, v in ex.get("mpc", {}).items():  # Nässe/Schnee am Boden: RainAmount, SnowAmount (0–1)
        unreal.MaterialLibrary.set_scalar_parameter_value(w, mpc_rain, k, float(v))
    if "rain" in ex:
        unreal.MaterialLibrary.set_scalar_parameter_value(w, mpc_rain, "RainAmount", 1.0)

        def fill(s):
            s.weighted_blendables = unreal.WeightedBlendables(array=[unreal.WeightedBlendable(weight=1.0, object=rain_pp)])
        change_pp(pc, fill)
    fog = unreal.GameplayStatics.get_actor_of_class(w, unreal.ExponentialHeightFog)
    if fog and st["fog"] is None:
        st["fog"] = tuple(fog.component.get_editor_property(n) for n in
                          ("enable_volumetric_fog", "volumetric_fog_extinction_scale", "fog_height_falloff",
                           "volumetric_fog_scattering_distribution", "fog_inscattering_luminance", "volumetric_fog_emissive",
                           "volumetric_fog_albedo", "volumetric_fog_start_distance"))
    if ex.get("fp") is not None:  # Ich-Sicht an/aus (Fotos aus Spieler-Sicht ohne eigene Figur im Bild)
        comps = {k.get_name(): k for k in pc.get_controlled_pawn().get_components_by_class(unreal.ActorComponent)}
        comps["AshCameraMode"].call_method("SetFirstPerson", (bool(ex["fp"]), False))
        print("ASH-LOOK Ich-Sicht", comps["AshCameraMode"].get_editor_property("bFirstPerson"))
    if fog:
        c = fog.component
        if "vfog" in ex:
            c.set_volumetric_fog(True)
            c.set_volumetric_fog_extinction_scale(float(ex["vfog"]))
        if "falloff" in ex:
            c.set_fog_height_falloff(float(ex["falloff"]))
        if "fogcolor" in ex:  # Farbe des Fern-Nebels (über VolumetricFogDistance hinaus)
            c.set_fog_inscattering_color(unreal.LinearColor(*ex["fogcolor"], 1.0))
        if "valbedo" in ex:  # Farbe/Helligkeit, mit der der Volumennebel Licht zurückwirft (0–255)
            c.set_volumetric_fog_albedo(unreal.Color(r=int(ex["valbedo"][0]), g=int(ex["valbedo"][1]), b=int(ex["valbedo"][2]), a=255))
        if "vemissive" in ex:  # Eigenleuchten des Volumennebels: hellt ihn gleichmäßig auf (grau-weiß statt Sonnenfarbe)
            c.set_volumetric_fog_emissive(unreal.LinearColor(*ex["vemissive"], 1.0))
        if "sunvol" in ex:  # wie stark die Sonne den Volumennebel beleuchtet (weniger = Nebel grauer, vom Himmelslicht)
            sun = unreal.GameplayStatics.get_actor_of_class(w, unreal.DirectionalLight)
            if sun:
                lc = sun.light_component
                st.setdefault("sunvol", (lc, lc.get_editor_property("volumetric_scattering_intensity")))
                lc.set_volumetric_scattering_intensity(float(ex["sunvol"]))
        if "vstart" in ex:  # Volumennebel erst ab dieser Entfernung (cm) – gegen den Schein der Fackel direkt vor der Kamera
            c.set_volumetric_fog_start_distance(float(ex["vstart"]))
        if "torchvol" in ex:  # Lichter an Gegenständen der Figur (Fackel in der Hand): Stärke im Volumennebel
            for a in pc.get_controlled_pawn().get_attached_actors():
                for lc in a.get_components_by_class(unreal.LightComponent):
                    st.setdefault("torch", []).append((lc, lc.get_editor_property("volumetric_scattering_intensity")))
                    lc.set_volumetric_scattering_intensity(float(ex["torchvol"]))
            print("ASH-LOOK Fackel-Lichter:", len(st.get("torch", [])))
        if "vscatter" in ex:  # Streuung nach vorn: Lichtschein um Sonne und Fackeln (0 gleichmäßig … 0,9 stark)
            c.set_volumetric_fog_scattering_distribution(float(ex["vscatter"]))
        if "fog2" in ex:  # zweite Nebelschicht: Bodennebel. above = Höhe über den Füßen (oder abs = feste Höhe) in cm
            f2 = ex["fog2"]
            feet = pc.get_controlled_pawn().get_actor_location().z - 90.0
            z = float(f2["abs"]) if "abs" in f2 else feet + float(f2.get("above", 0.0))
            c.set_second_fog_density(float(f2["density"]))
            c.set_second_fog_height_falloff(float(f2["falloff"]))
            c.set_second_fog_height_offset(z - fog.get_actor_location().z)
    if "skylum" in ex:  # DVS: Helligkeit des Himmels (SkyAtmosphere) relativ zur Sonne
        dvs = unreal.GameplayStatics.get_actor_of_class(w, unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky").generated_class())
        sa = dvs.get_component_by_class(unreal.SkyAtmosphereComponent)
        st.setdefault("skylum", (sa, sa.get_editor_property("sky_luminance_factor")))
        sa.set_sky_luminance_factor(unreal.LinearColor(*([float(ex["skylum"])] * 3), 1.0))
    if "lx" in ex:  # Local Exposure (helle Bereiche) am Bauteil LocalExposure des Himmels-Treibers
        drv = unreal.GameplayStatics.get_actor_of_class(w, unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class())
        for pp in drv.get_components_by_class(unreal.PostProcessComponent):
            if pp.get_name().startswith("LocalExposure"):
                s2 = pp.settings
                st.setdefault("lx", (pp, s2.local_exposure_highlight_contrast_scale))
                s2.local_exposure_highlight_contrast_scale = float(ex["lx"])
                pp.settings = s2
    if "cubes" in ex:  # MGE-Nebelwürfel (MI_VolumeFogNoisy) im Tal: Dichte × Faktor
        mi = unreal.load_asset("/Game/Vendor/MedievalGameEnvironment/Effects/VolumeFog/Materials/MI_VolumeFogNoisy")
        n = 0
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
            comp = a.static_mesh_component
            mats = comp.get_materials()
            if mi in mats:
                st.setdefault("cubes", []).append((comp, list(mats)))
                mid = comp.create_dynamic_material_instance(mats.index(mi), mi)
                for k, v in ex["cubes"].items():
                    mid.set_scalar_parameter_value(k, float(v))
                n += 1
        print("ASH-LOOK Nebelwürfel geändert:", n)
    if "ns_fog" in ex:  # Niagara-Nebel (z. B. ModularLostRuinKit NS_LocalFog) im Ring um die Figur
        nf = ex["ns_fog"]
        sysa = unreal.load_asset(nf.get("sys", "/Game/Vendor/ModularLostRuinKit/Effects/NS_LocalFog"))
        base = pc.get_controlled_pawn().get_actor_location()
        import math
        for k in range(int(nf.get("count", 6))):
            a = 2 * math.pi * k / int(nf.get("count", 6))
            r = float(nf.get("radius", 1500.0))
            loc = base + unreal.Vector(math.cos(a) * r, math.sin(a) * r, float(nf.get("z", -90.0)))
            comp = unreal.NiagaraFunctionLibrary.spawn_system_at_location(
                w, sysa, loc, unreal.Rotator(), unreal.Vector(*([float(nf.get("scale", 1.0))] * 3)), False)
            st["added"].append(comp)
    if "min_ev" in ex or "max_ev" in ex:
        def fill(s):
            if "min_ev" in ex:
                s.override_auto_exposure_min_brightness = True
                s.auto_exposure_min_brightness = float(ex["min_ev"])
            if "max_ev" in ex:
                s.override_auto_exposure_max_brightness = True
                s.auto_exposure_max_brightness = float(ex["max_ev"])
        change_pp(pc, fill)


def step():
    w, pc = host()
    mgr = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
    if st["phase"] == "set":
        st["i"] += 1
        if st["i"] >= len(SCENES):
            clear_extras(w, pc)
            print("ASH-LOOK fertig")
            les.editor_request_end_play()
            return None
        sc = SCENES[st["i"]]
        clear_extras(w, pc)
        mgr.call_method("SetSeasonIndex", (int(sc.get("season", 2)),))  # 0 Frühling, 1 Sommer, 2 Herbst, 3 Winter
        mgr.call_method("SetWeather", (tag("Ash.Weather." + sc.get("weather", "Clear")),))
        mgr.call_method("SetTimeOfDay", (float(sc.get("time", 12.0)),))
        # fester Standpunkt (die Startplätze der beiden Spieler wechseln zufällig; der eine steht an einer Wand)
        x, y, z = sc.get("pos", [273.0, 2250.0, 175.0])
        pc.get_controlled_pawn().set_actor_location(unreal.Vector(x, y, z), False, True)
        pc.set_control_rotation(unreal.Rotator(roll=0, pitch=float(sc.get("pitch", -5.0)), yaw=float(sc.get("yaw", 0.0))))
        apply_extras(w, pc, sc.get("extras", {}))
        st["phase"] = "shot"
        return float(sc.get("wait", WAIT))
    sc = SCENES[st["i"]]
    loc = pc.get_controlled_pawn().get_actor_location()
    fps = st.get("frames", 0) / st["ftime"] if st.get("ftime") else 0.0
    st["frames"], st["ftime"] = 0, 0.0
    print(f"ASH-LOOK shot {st['i']:02d} {sc['name']} @ {loc.x:.0f},{loc.y:.0f},{loc.z:.0f} | {fps:.1f} Bilder/s")
    if sc.get("probe"):  # Himmelswerte zum Vergleich (Sonne, Himmelslicht, Nebel, MGE-Wolken)
        sun = unreal.GameplayStatics.get_actor_of_class(w, unreal.DirectionalLight)
        sky = unreal.GameplayStatics.get_actor_of_class(w, unreal.SkyLight)
        fog = unreal.GameplayStatics.get_actor_of_class(w, unreal.ExponentialHeightFog)
        atm = unreal.GameplayStatics.get_actor_of_class(w, unreal.SkyAtmosphere)
        clouds = unreal.load_asset("/Game/Vendor/MedievalGameEnvironment/Materials/Masters/ParameterCollection/GPC_VolClouds")
        vals = {"sun": round(sun.light_component.intensity, 2) if sun else None,
                "sky": round(sky.light_component.intensity, 2) if sky else None,
                "fog": round(fog.component.fog_density, 4) if fog else None,
                "rayleigh": round(atm.get_component_by_class(unreal.SkyAtmosphereComponent).get_editor_property("rayleigh_scattering_scale"), 4) if atm else None,
                "mie": round(atm.get_component_by_class(unreal.SkyAtmosphereComponent).get_editor_property("mie_scattering_scale"), 4) if atm else None}
        if clouds:
            for n in ("Density", "Bias", "Cloud 2 Density"):
                vals[n] = round(unreal.MaterialLibrary.get_scalar_parameter_value(w, clouds, n), 3)
        print("ASH-LOOK probe", vals)
    if sc.get("fogprobe", True):  # Bodennebel des Himmels-Treibers (Tools/add_fog.mjs)
        drv = unreal.GameplayStatics.get_actor_of_class(w, unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class())
        fog = unreal.GameplayStatics.get_actor_of_class(w, unreal.ExponentialHeightFog)
        if drv and fog:
            sfd = fog.component.get_editor_property("second_fog_data")
            print(f"ASH-LOOK nebel: Boden {drv.get_editor_property('GroundFogAmount'):.3f} Morgen {drv.get_editor_property('MorningAmount'):.2f} "
                  f"Schwaden {drv.get_editor_property('WispAmount'):.2f}×{len(drv.get_editor_property('Wisps'))} | 2. Schicht {sfd.fog_density:.3f} "
                  f"Abfall {sfd.fog_height_falloff:.2f} Höhe {fog.get_actor_location().z + sfd.fog_height_offset:.0f} | Tag {mgr.get_editor_property('DayCount')}")
            c = fog.component
            g = lambda n: c.get_editor_property(n)
            print(f"ASH-LOOK nebel2: Dichte {g('fog_density'):.4f} Abfall {g('fog_height_falloff'):.3f} Vol {g('enable_volumetric_fog')} Ext {g('volumetric_fog_extinction_scale'):.2f} "
                  f"Albedo {g('volumetric_fog_albedo').export_text()} Farbe {g('fog_inscattering_luminance').export_text()} Dir {g('directional_inscattering_luminance').export_text()} "
                  f"MaxDeck {g('fog_max_opacity'):.2f} Start {g('start_distance'):.0f} Streu {g('volumetric_fog_scattering_distribution'):.2f}")
    if sc.get("debug"):
        cams = pc.get_controlled_pawn().get_components_by_class(unreal.CameraComponent)
        print("ASH-LOOK debug cams", [(c.get_name(), c.is_active(), round(c.post_process_blend_weight, 2)) for c in cams],
              "view", pc.player_camera_manager.get_camera_location())
        for comp in st["added"]:
            print("ASH-LOOK debug fx", comp.get_path_name(), comp.is_active(), comp.is_visible(), comp.get_asset(),
                  comp.get_world_location(), comp.get_variable_float if False else "")
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
    st["phase"] = "set"
    return 1.5


def tick(dt):
    st["t"] += dt
    if st["phase"] == "shot" and st["t"] > st["next"] - 5.0:  # Bildrate der letzten 5 s vor dem Foto (Editor, beide Fenster)
        st["frames"] = st.get("frames", 0) + 1
        st["ftime"] = st.get("ftime", 0.0) + dt
    if st["i"] >= len(SCENES):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    if st["t"] < st["next"]:
        return
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    pc = unreal.GameplayStatics.get_player_controller(ws[0], 0) if ws else None
    if st["i"] < 0 and not st.get("ready"):
        st["next"] = st["t"] + (2.0 if pc is None or pc.get_controlled_pawn() is None else 8.0)  # das Tal lädt noch
        st["ready"] = pc is not None and pc.get_controlled_pawn() is not None
        return
    try:
        wait = step()
        if wait is None:
            st["i"] = len(SCENES)
        else:
            st["next"] = st["t"] + wait
    except Exception as e:
        print(f"ASH-LOOK Fehler in Szene {st['i']}: {e}")
        st["i"] = len(SCENES)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"ASH-LOOK gestartet ({len(SCENES)} Szenen)")
