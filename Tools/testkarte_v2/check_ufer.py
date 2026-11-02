# Testkarte V2 (S7even 02.11.: „aus dem Wasser kommt man fast nicht an Land“): Figur läuft aus Fluss, Teich und Meer geradeaus ans Ufer. Jede halbe Sekunde Ort, Boden, Bewegungsart und Tempo; Urteil: an Land oder hängen geblieben. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_ufer.py ASH-UFERCHECK   (Editor offen mit L_AshTests_V2, kein Play)
import json, math
import unreal

TAG = "ASH-UFERCHECK"
GS = unreal.GameplayStatics
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
FY = 138 + 5 * math.sin(2 * math.pi * (60 + 170) / 120)
# Name, Start x, y (cm), Gierwinkel zum Ufer. Fluss bei x 60 m nach Norden, Teich und Meer nach Westen
ALLE = {"Fluss": (6000, FY * 100, -90), "Teich": (-2800, 8200, 180), "Meer": (17500, 1000, 180), "West": (-28300, 0, 0), "Nord": (0, -39700, 90), "Sued": (0, 28800, -90)}
# Orte aus Ash/Saved/ash_ufer_teil.txt, je Lauf höchstens zwei (Play bis 40 s)
ORTE = [(n, *ALLE[n]) for n in open("G:/Game/Ash/Saved/ash_ufer_teil.txt").read().split()]
st = {"t": 0.0, "i": -1, "t0": 0.0, "weiter": 0.0, "fehler": []}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def boden(x, y):
    t = unreal.SystemLibrary.line_trace_single(welt(), unreal.Vector(x, y, 1500), unreal.Vector(x, y, -1500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [GS.get_player_pawn(welt(), 0)], unreal.DrawDebugTrace.NONE, True)
    return round(t.to_tuple()[4].z) if t else None


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        if st["t"] < 8.0:
            return
        p = GS.get_player_pawn(welt(), 0)
        if st["i"] < 0 or st["t"] - st["t0"] > 14.0:
            if st["i"] >= 0:
                m = p.get_movement_component().movement_mode
                z = boden(p.get_actor_location().x, p.get_actor_location().y)
                an_land = z is not None and z > -30 and m == unreal.MovementMode.MOVE_WALKING
                print(TAG, ORTE[st["i"]][0], "Ende:", "an Land" if an_land else "NICHT an Land", "nach", st.get("land", "-"), "s")
                if not an_land:
                    st["fehler"].append(ORTE[st["i"]][0])
            st["i"] += 1; st["t0"] = st["t"]; st["weiter"] = st["t"]; st.pop("land", None)
            if st["i"] >= len(ORTE):
                les.editor_request_end_play(); st["i"] = 99; st["t0"] = 1e9
                return
            n, x, y, g = ORTE[st["i"]]
            p.set_actor_location(unreal.Vector(x, y, -120), False, False)
            p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=g))
        n, x, y, g = ORTE[st["i"]]
        if st["t"] - st["t0"] < 1.0:
            return
        r = math.radians(g)
        p.add_movement_input(unreal.Vector(math.cos(r), math.sin(r), 0), 1.0)
        if st["t"] >= st["weiter"]:
            st["weiter"] = st["t"] + 0.5
            l, v = p.get_actor_location(), p.get_velocity()
            m = p.get_movement_component().movement_mode
            if m == unreal.MovementMode.MOVE_WALKING and "land" not in st:
                st["land"] = round(st["t"] - st["t0"], 1)
            print(TAG, n, f"{st['t'] - st['t0']:.1f}s x {l.x:.0f} y {l.y:.0f} z {l.z:.0f} Boden {boden(l.x, l.y)} {str(m).split('.')[-1]} Tempo {math.hypot(v.x, v.y):.0f}")
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        print(f"{TAG} {'PASSED' if not st['fehler'] else 'FAILED'} nicht an Land: {st['fehler']}")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
