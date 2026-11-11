# Fehlersuche "ich sehe keinen Nebel" (02.10.2026, S7even auf L_AshTests mit ke * SetWeatherIndex 1): startet Play im
# geladenen Level, 9 Uhr klar → Foto + Nebelwerte, dann Wetter Nebel → nach 12 s Foto + Nebelwerte. Speichert nichts.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_fog.py   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "i": 0}


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    return ws[0]


def measure(tag):
    w = host()
    m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
    fogs = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.ExponentialHeightFog)
    print(f"ASH-DIAGFOG {tag}: Karte {w.get_name()} | {m.call_method('GetClockText') if m else 'kein Manager'} | "
          f"FogBlend {m.get_editor_property('FogBlend'):.3f} | Höhennebel-Actors {len(fogs)}" if m else f"ASH-DIAGFOG {tag}: kein Manager")
    for f in fogs:
        c = f.component
        g = lambda n: c.get_editor_property(n)
        print(f"ASH-DIAGFOG    {f.get_actor_label() if hasattr(f, 'get_actor_label') else f.get_name()} z={f.get_actor_location().z:.0f} "
              f"Dichte {g('fog_density'):.4f} Abfall {g('fog_height_falloff'):.4f} MaxDeckkraft {g('fog_max_opacity'):.2f} "
              f"Start {g('start_distance'):.0f} Volumen {g('enable_volumetric_fog')} VolExt {g('volumetric_fog_extinction_scale'):.2f} "
              f"Farbe {g('fog_inscattering_luminance')} 2. Dichte {g('second_fog_data').fog_density:.4f}")
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    if pawn:
        print(f"ASH-DIAGFOG    Spieler z={pawn.get_actor_location().z:.0f}")
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900")


STEPS = [(12.0, lambda: [unreal.SystemLibrary.execute_console_command(host(), c) for c in ("ke * SetTimeOfDay 9", "ke * SetWeatherIndex 0")]),
         (20.0, lambda: measure("klar 9 Uhr")),
         (21.0, lambda: unreal.SystemLibrary.execute_console_command(host(), "ke * SetWeatherIndex 1")),
         (33.0, lambda: measure("Nebel nach 12 s")),
         (35.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGFOG fertig")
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
        print("ASH-DIAGFOG Fehler", e)
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DIAGFOG: Play läuft")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshTests"):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("ASH-DIAGFOG: ungespeicherte Karten-Änderungen")
    les.load_level("/Game/Ash/Dev/Maps/L_AshTests")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGFOG gestartet")
