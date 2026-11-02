# Testkarte V2: Helligkeit in den fünf Häusern und im Stall, dazu draußen als Vergleich (Lumen an, wie im Spiel). Bilder nach Ash/Saved/Screenshots/WindowsEditor/innen_<Name>.png, Auswertung: Tools/testkarte_v2/innenlicht_werte.py. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_innenlicht.py ASH-LICHTCHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json, pathlib
import unreal

TAG = "ASH-LICHTCHECK"
GS = unreal.GameplayStatics
SL = unreal.SystemLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
HAEUSER = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))["grundriss"]["haeuser"]
ORTE = [(h["info"][:5], h["x"] * 100, h["y"] * 100, 170) for i, h in enumerate(HAEUSER)] + [("stall", 12650, 300, 170), ("draussen", 3000, 2500, 170)]
FOLGE = [(n, x, y, z, True) for n, x, y, z in ORTE] + []
st = {"t": 0.0, "i": 0, "bild": False}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        if st["t"] < 8.0:
            return
        if st["t"] < 1000 and st["i"] == 0 and not st.get("los"):
            st["los"] = True; st["t"] = 8.0
            m = next((a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if "WeatherManager" in a.get_class().get_name()), None)
            s = GS.load_game_from_slot("AshSettings", 0)
            print(TAG, "gemerkt LumenOff", s.get_editor_property("LumenOff") if s else None, "Schalter", SL.get_console_variable_int_value("r.Lumen.DiffuseIndirect.Allow"), "Wetter", m.get_name() if m else None)
        if st["i"] >= len(FOLGE):
            SL.execute_console_command(welt(), "r.Lumen.DiffuseIndirect.Allow 1")
            SL.execute_console_command(welt(), "r.Lumen.Reflections.Allow 1")
            les.editor_request_end_play(); st["i"] = 99
            return
        n, x, y, z, an = FOLGE[st["i"]]
        if not st["bild"]:
            wert = "1" if an else "0"
            SL.execute_console_command(welt(), f"r.Lumen.DiffuseIndirect.Allow {wert}")
            SL.execute_console_command(welt(), f"r.Lumen.Reflections.Allow {wert}")
            p = GS.get_player_pawn(welt(), 0)
            p.set_actor_location(unreal.Vector(x, y, z), False, False)
            p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-5.0, yaw=60.0))
            st["bild"] = True; st["t0"] = st["t"]
        elif st["t"] - st["t0"] > 4.0:
            SL.execute_console_command(welt(), f"HighResShot 640x360 innen_{n}")
            print(TAG, "Bild", n, p_text(), "Bilder/s", round(1 / max(dt, .001)))
            st["bild"] = False; st["i"] += 1
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        print(f"{TAG} PASSED {len(FOLGE)} Bilder")


def p_text():
    l = GS.get_player_pawn(welt(), 0).get_actor_location()
    return f"{round(l.x)} {round(l.y)} {round(l.z)}"


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
