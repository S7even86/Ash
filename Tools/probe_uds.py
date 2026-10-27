# UDS-Messung (nur messen): Play auf der offenen Karte mit 1 Spieler, nach 3 s Wetter-Vorlage sofort setzen,
# nach 10 s Einschwingen 10 s lang Bildzeit (Mittel, 95-%-Wert, schlechtestes Bild). Ohne Vorlage: Wetter wie auf der Karte.
# Vorlage per Datei G:/Game/Ash/Saved/probe_uds_weather.txt (z. B. "Rain", wird gelöscht); Namen: /Game/UltraDynamicSky/
# Blueprints/Weather_Effects/Weather_Presets. Aufruf: Tools/run_check.sh Tools/probe_uds.py ASH-UDSPERF
import json
import os
import unreal

TAG = "ASH-UDSPERF"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
_wf = "G:/Game/Ash/Saved/probe_uds_weather.txt"
PRESET = open(_wf, encoding="utf-8").read().strip() if os.path.exists(_wf) else ""
if os.path.exists(_wf):
    os.remove(_wf)
preset_obj = unreal.load_asset(f"/Game/UltraDynamicSky/Blueprints/Weather_Effects/Weather_Presets/{PRESET}") if PRESET else None
print(f"{TAG} Wetter: {PRESET or 'wie Karte'}")
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))
BASE = ("t.MaxFPS 0", "r.VSync 0", "t.UnsteadyFrameRate 1", "r.ScreenPercentage 100")
st = {"t": 0.0, "dts": [], "done": False}


def world():
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    return ws[0] if ws else None


def tick(dt):
    try:
        st["t"] += dt
        w = world()
        if w and not st.get("uncapped"):
            for cmd in BASE:
                unreal.SystemLibrary.execute_console_command(w, cmd)
            st["uncapped"] = True
        if w and preset_obj and st["t"] >= 3.0 and not st.get("set"):
            st["set"] = True
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if a.get_class().get_name() == "Ultra_Dynamic_Weather_C":
                    a.call_method("Change Weather", (preset_obj, 0.0))
                    print(f"{TAG} Vorlage gesetzt: {PRESET}")
        if w and st["t"] >= 10.0 and not st.get("shown"):
            st["shown"] = True
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if a.get_class().get_name() == "Ultra_Dynamic_Weather_C":
                    s = a.get_editor_property("Local Weather State")  # Wetter-Zustand, den UDW gerade zeigt
                    vals = []
                    for p in ("Rain", "Snow", "Cloud Coverage", "Fog", "Wind Intensity", "Thunder/Lightning"):
                        try:
                            vals.append(f"{p}={s.get_editor_property(p):.2f}")
                        except Exception:
                            vals.append(f"{p}=?")
                    print(f"{TAG} Wetterwerte: {', '.join(vals)}")
        if w and 10.0 <= st["t"] < 20.0:
            st["dts"].append(unreal.GameplayStatics.get_world_delta_seconds(w))
        if w and st["t"] >= 20.0 and not st["done"]:
            st["done"] = True
            d = sorted(st["dts"])
            if d:
                mean = sum(d) / len(d)
                print(f"{TAG} Bilder {len(d)}: Mittel {mean * 1000:.1f} ms ({1 / mean:.0f} fps), 95 % {d[int(len(d) * 0.95) - 1] * 1000:.1f} ms, "
                      f"schlechtestes {d[-1] * 1000:.1f} ms")
            les.editor_request_end_play()
        if st["done"] and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} PASSED (nur Messung)")
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()
        cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
        print(f"{TAG} FAILED {e}")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
