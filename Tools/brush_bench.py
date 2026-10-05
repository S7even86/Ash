"""Messlauf Brushify-Tal (05.10., S7even: "mehr fps ohne auf Qualität zu verzichten"). Ein Play-Durchlauf:
klares Wetter + Uhrzeit setzen, Überblendung abwarten (mind. 25 s, bis der Bodennebel weg ist), dann je Ort: Spieler hinsetzen, 5 s warten, 6 s Bildrate messen, Bild.
Optionale Konsolenbefehle gelten für den ganzen Lauf (zum A/B-Vergleich von Einstellungen).
Aufruf: Tools/run_check.sh "Tools/brush_bench.py <Name> [Uhrzeit] [Befehl+mit+Plus ...]" ASH-BENCH
Bilder: Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png (Reihenfolge Start, Felsen, Dorf); Werte: Ash/Saved/Bench/<Name>.json"""
import json
import math
import sys
import unreal

TAG = "ASH-BENCH"
NAME = sys.argv[1] if len(sys.argv) > 1 else "lauf"
HOUR = float(sys.argv[2]) if len(sys.argv) > 2 else 13.0
CMDS = [c.replace("+", " ") for c in sys.argv[3:]]
# 05.10.: "Felsen" (1380/880) lag im Banditenlager -> Banditen verfälschten Bild und Bildrate; jetzt Blick vom Flussufer über
# See 2 zum großen See (alle Stellen > 250 m vom Lager, es schläft also)
SPOTS = [("Start", 1322, 1147, 1288, 1196), ("Fluss", 1200, 1010, 1046, 875), ("Dorf", 1330, 1170, 1451, 1480)]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
MGR = unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class()
st = {"t": 0.0, "phase": "warm", "spot": 0, "t0": 0.0, "dts": [], "res": []}


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def fog_density():
    f = unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.ExponentialHeightFog)
    return f[0].component.get_editor_property("fog_density") if f else -1


def ground_fog():
    f = unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.ExponentialHeightFog)
    return f[0].component.get_editor_property("second_fog_data").fog_density if f else 0.0


def setup():
    w = world()
    for c in CMDS:      # alten Wert merken: Konsolenwerte bleiben im Editor über Play-Läufe hinweg bestehen (05.10.: Reihe verfälscht)
        name = c.split()[0]
        st.setdefault("restore", []).append((name, unreal.SystemLibrary.get_console_variable_string_value(name)))
        unreal.SystemLibrary.execute_console_command(w, c)
    m = unreal.GameplayStatics.get_all_actors_of_class(w, MGR)
    if m:
        t = unreal.GameplayTag()
        t.import_text('(TagName="Ash.Weather.Clear")')
        m[0].call_method("SetWeather", (t,))
        m[0].call_method("SetTimeOfDay", (HOUR,))
    print(f"{TAG} {NAME}: Wetter klar, {HOUR} Uhr, Befehle {CMDS}")


def place(i):
    _, x, y, tx, ty = SPOTS[i]
    w = world()
    p = unreal.GameplayStatics.get_player_pawn(w, 0)
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x * 100, y * 100, 60000), unreal.Vector(x * 100, y * 100, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [p], unreal.DrawDebugTrace.NONE, True)
    p.set_actor_location(unreal.Vector(x * 100, y * 100, hit.to_tuple()[4].z + 120), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0, pitch=-8, yaw=math.degrees(math.atan2(ty - y, tx - x))))


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        for name, val in st.get("restore", []):
            unreal.SystemLibrary.execute_console_command(None, f"{name} {val}")
        print(f"{TAG} {NAME} FAILED Fehler {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
    st["t"] += dt
    ph = st["phase"]
    if ph == "warm" and st["t"] > 6:
        setup()
        st["phase"], st["t0"] = "blend", st["t"]
    elif ph == "blend" and st["t"] - st["t0"] > 25 and (ground_fog() < 0.02 or st["t"] - st["t0"] > 150):
        # 05.10.: Startwetter ist zufällig; der Bodennebel blendet nach "klar" nur langsam aus (nach 25 s noch ~20 %) ->
        # warten, bis er wirklich weg ist (höchstens 150 s), sonst sind Bilder und Bildrate nicht vergleichbar
        print(f"{TAG} {NAME}: Bodennebel {ground_fog():.3f} nach {st['t'] - st['t0']:.0f} s")
        place(0)
        st["phase"], st["t0"] = "settle", st["t"]
    elif ph == "settle" and st["t"] - st["t0"] > 5:
        st["phase"], st["t0"], st["dts"] = "measure", st["t"], []
    elif ph == "measure":
        st["dts"].append(dt)
        if st["t"] - st["t0"] > 6:
            d = st["dts"]
            fps = len(d) / sum(d)
            name = SPOTS[st["spot"]][0]
            st["res"].append({"ort": name, "fps": round(fps, 1), "langsamstes_ms": round(max(d) * 1000), "nebel": round(fog_density(), 4)})
            print(f"{TAG} {NAME} {name}: {fps:.0f} fps (langsamstes {max(d) * 1000:.0f} ms), Nebeldichte {fog_density():.4f}")
            unreal.SystemLibrary.execute_console_command(world(), "HighResShot 1600x900")
            st["spot"] += 1
            if st["spot"] < len(SPOTS):
                place(st["spot"])
                st["phase"], st["t0"] = "settle", st["t"]
            else:
                st["phase"], st["t0"] = "end", st["t"]
    elif ph == "end" and st["t"] - st["t0"] > 2:
        for name, val in st.get("restore", []):
            unreal.SystemLibrary.execute_console_command(world(), f"{name} {val}")
        st["phase"] = "done"
        les.editor_request_end_play()
    elif ph == "done" and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        avg = sum(r["fps"] for r in st["res"]) / max(1, len(st["res"]))
        json.dump({"name": NAME, "stunde": HOUR, "befehle": CMDS, "orte": st["res"], "mittel": round(avg, 1)},
                  open(f"G:/Game/Ash/Saved/Bench/{NAME}.json", "w"), indent=1)
        print(f"{TAG} {NAME} Mittel {avg:.0f} fps PASSED")


import os
os.makedirs("G:/Game/Ash/Saved/Bench", exist_ok=True)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
