# Testkarte V2 (hof3_wege.py): Figur läuft von der Straße durch das Tor der Arena und durch Tor und Tür des Materialraums. Urteil: jeden Wegpunkt erreicht oder hängen geblieben. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_hof3.py ASH-HOF3CHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json, math
import unreal

TAG = "ASH-HOF3CHECK"
GS = unreal.GameplayStatics
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
# Name, Wegpunkte in m (erster = Start auf der Straße)
WEGE = [("Arena", [(-28, -53), (-28, -60), (-28, -72)]), ("Materialraum", [(56, -53), (56, -62), (80, -68), (80, -90)])]
st = {"t": 0.0, "w": -1, "i": 0, "t0": 0.0, "fehler": []}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        if st["t"] < 6.0 or st["w"] == 99:
            return
        p = GS.get_player_pawn(welt(), 0)
        if st["w"] < 0 or st["i"] >= len(WEGE[st["w"]][1]):
            if st["w"] >= 0:
                print(TAG, WEGE[st["w"]][0], "durchgelaufen")
            st["w"] += 1; st["i"] = 1; st["t0"] = st["t"]
            if st["w"] >= len(WEGE):
                st["w"] = 99; les.editor_request_end_play()
                return
            x, y = WEGE[st["w"]][1][0]
            p.set_actor_location(unreal.Vector(x * 100, y * 100, 120), False, False)
            return
        x, y = WEGE[st["w"]][1][st["i"]]
        l = p.get_actor_location()
        d = unreal.Vector(x * 100 - l.x, y * 100 - l.y, 0)
        if d.length() < 150:
            print(TAG, WEGE[st["w"]][0], "Punkt", (x, y), "nach", round(st["t"] - st["t0"], 1), "s")
            st["i"] += 1; st["t0"] = st["t"]
            return
        if st["t"] - st["t0"] > 9.0:
            print(TAG, "FEHLER", WEGE[st["w"]][0], "hängt bei", round(l.x), round(l.y), "vor", (x, y))
            st["fehler"].append(WEGE[st["w"]][0]); st["i"] = 99
            return
        p.add_movement_input(d.normal(), 1.0)
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        print(f"{TAG} {'PASSED' if not st['fehler'] else 'FAILED'} hängen geblieben: {st['fehler']}")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
