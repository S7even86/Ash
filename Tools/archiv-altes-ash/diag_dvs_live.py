# Fehlersuche DVS im Spiel (02.10.2026): Play im geladenen Level, Regen → nach 25 s Tick-Abschnitt des Wettermanagers,
# Bewölkung, DVS-Coverage, MPC_Cloud-Werte und DVS-Multiplikatoren in jeder Welt. Speichert nichts.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_dvs_live.py   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
dvs_cls = unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky").generated_class()
mpc = unreal.load_asset("/Game/Vendor/DynamicVolumetricSky/Materials/Sky/MPC_Cloud")
st = {"t": 0.0, "i": 0}


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def measure(tag):
    for i, w in enumerate(worlds()):
        m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
        d = unreal.GameplayStatics.get_actor_of_class(w, dvs_cls)
        tick = m.get_editor_property("primary_actor_tick").get_editor_property("tick_group")
        print(f"ASH-DVSLIVE {tag} Welt {i + 1}: Tick {tick} | Bewölkung {m.get_editor_property('OvercastBlend'):.2f} | "
              f"DVS Coverage {d.get_editor_property('Coverage'):.3f} Sonne× {d.get_editor_property('SunIntensityMultiplier'):.0f} "
              f"Himmel× {d.get_editor_property('SkyLightIntensityMultiplier'):.2f} | MPC Coverage {unreal.MaterialLibrary.get_scalar_parameter_value(w, mpc, 'Coverage'):.3f} "
              f"Density {unreal.MaterialLibrary.get_scalar_parameter_value(w, mpc, 'Density'):.3f}")
        sa = d.get_component_by_class(unreal.SkyAtmosphereComponent)
        lights = [(c.get_name(), round(c.intensity, 1), c.get_editor_property("light_color").export_text(), c.is_visible()) for c in d.get_components_by_class(unreal.DirectionalLightComponent)]
        print(f"ASH-DVSLIVE {tag}   Zeit {d.get_editor_property('CurrentTime'):.2f} SunHeight {d.get_editor_property('SunHeight'):.2f} | Rayleigh× {sa.get_editor_property('rayleigh_scattering_scale'):.2f} "
              f"Mie× {sa.get_editor_property('mie_scattering_scale'):.4f} Lum {sa.get_editor_property('sky_luminance_factor').export_text()} | Lichter {lights}")


STEPS = [(12.0, lambda: [unreal.SystemLibrary.execute_console_command(worlds()[0], c) for c in ("ke * SetTimeOfDay 14", "ke * SetWeatherIndex 0")]),
         (20.0, lambda: measure("klar")),
         (20.5, lambda: unreal.SystemLibrary.execute_console_command(worlds()[0], "ke * SetWeatherIndex 2")),
         (45.0, lambda: measure("Regen")),
         (46.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DVSLIVE fertig")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        print("ASH-DVSLIVE Fehler", e)
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DVSLIVE: Play läuft")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DVSLIVE gestartet")
