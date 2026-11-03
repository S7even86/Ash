# Testkarte V2: Schmiede bei Nacht gegen Haus und draußen, dazu am Tag Schmiede und Holzstall (Boden ohne Gras). Bilder per HighResShot, Auswertung unten als Kommentar: die fünf neuesten HighresScreenshot*.png in dieser Reihenfolge. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_schmiede_nacht.py ASH-NACHTCHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json
import unreal

TAG = "ASH-NACHTCHECK"
GS = unreal.GameplayStatics
SL = unreal.SystemLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
# Name, x, y, Blick, Stunde
FOLGE = [("Stall_Tag", 12950, 300, -90, 12.0), ("Schmiede_Tag", 4400, -3000, 60, 12.0), ("Schmiede_Nacht", 4400, -3000, 60, 0.0), ("Waffenkammer_Nacht", -3889, -4061, 60, 0.0), ("draussen_Nacht", 3000, 2500, 60, 0.0)]
st = {"t": 0.0, "i": 0, "bild": False}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def uhr(h):
    m = next((a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if "WeatherManager" in a.get_class().get_name()), None)
    if m:
        m.call_method("SetTimeOfDay", (h,))
        return "Wettermanager"
    u = next(a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if a.get_class().get_name() == "Ultra_Dynamic_Sky_C")
    u.set_editor_property("Time of Day", h * 100.0)
    return "UDS"


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        if st["t"] < 8.0 or st["i"] == 99:
            return
        if st["i"] >= len(FOLGE):
            les.editor_request_end_play(); st["i"] = 99
            return
        n, x, y, g, h_ = FOLGE[st["i"]]
        if not st["bild"]:
            print(TAG, n, "Uhr über", uhr(h_))
            p = GS.get_player_pawn(welt(), 0)
            p.set_actor_location(unreal.Vector(x, y, 170), False, False)
            p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-5.0, yaw=g))
            st["bild"] = True; st["t0"] = st["t"]
        elif st["t"] - st["t0"] > 4.0:
            SL.execute_console_command(welt(), f"HighResShot 960x540 nacht_{n}")
            st["bild"] = False; st["i"] += 1
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        print(f"{TAG} PASSED {len(FOLGE)} Bilder")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
