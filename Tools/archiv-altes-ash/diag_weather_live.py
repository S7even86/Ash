# Fehlersuche "Anzeige klar, aber es regnet" (01.10.2026): startet Play im geladenen Level, misst nach 15 und 30 s in jeder
# Welt Wetter, Anzeige, Regen-/Schnee-Stärke, Spawnraten, Nässe und alle aktiven Niagara-Systeme mit Besitzer.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mgr_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
drv_cls = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshSkyDriver").generated_class()
st = {"t": 0.0, "done": [], "marks": [15.0, 30.0]}


def measure():
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        m = unreal.GameplayStatics.get_actor_of_class(w, mgr_cls)
        d = unreal.GameplayStatics.get_actor_of_class(w, drv_cls)
        who = "Host" if unreal.GameplayStatics.get_game_mode(w) else "Mitspieler"
        if not m or not d:
            print(f"ASH-DIAG {who}: Manager {bool(m)} Treiber {bool(d)}")
            continue
        print(f"ASH-DIAG t={st['t']:.0f} {who}: {m.get_editor_property('WeatherState').export_text()} | {m.call_method('GetClockText')} | "
              f"Regen {m.get_editor_property('RainBlend'):.2f} Schnee {m.get_editor_property('SnowBlend'):.2f} | "
              f"Rate {d.get_editor_property('RainRate'):.0f}/{d.get_editor_property('SnowRate'):.0f} | Nässe {d.get_editor_property('Wetness'):.2f} | "
              f"Bewölkung {m.get_editor_property('OvercastBlend'):.2f} Nebel {m.get_editor_property('FogBlend'):.2f}")
        for c in unreal.ObjectIterator(unreal.NiagaraComponent):
            try:
                if c.get_world() != w or not c.is_active():
                    continue
                a = c.get_asset()
                n = a.get_path_name() if a else "?"
                if any(k in n for k in ("Rain", "Snow", "rain", "snow", "Weather", "weather")):
                    o = c.get_owner()
                    print(f"ASH-DIAG    aktiv: {n} | Besitzer {o.get_name() if o else None} | Ort {c.get_world_location()}")
            except Exception:
                pass


def tick(dt):
    st["t"] += dt
    if st["marks"] and st["t"] >= st["marks"][0]:
        st["marks"].pop(0)
        try:
            measure()
        except Exception as e:
            print("ASH-DIAG Fehler", e)
        if not st["marks"]:
            print("ASH-DIAG fertig")
            les.editor_request_end_play()
    if not st["marks"] and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DIAG: Play läuft schon")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAG gestartet")
