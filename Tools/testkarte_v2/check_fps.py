# Testkarte V2: Bildrate mit dem Waldrand (S7even 29.10., nach Punkt 5 „Rand und Horizont“). Play mit 1 Spieler, die Figur nacheinander
# an vier Standpunkte, Blick zum Wald, je 3 s messen (Spielzeit-Abstände der Bilder); am Weststandpunkt zusätzlich mit ausgeblendetem
# Waldrand (nur in der Spielwelt, nichts gespeichert), um den Anteil der Bäume zu sehen.
# Aufruf: Tools/run_check.sh Tools/testkarte_v2/check_fps.py ASH-V2FPS   (Editor offen mit L_AshTests_V2, kein Play)
import json
import unreal

TAG = "ASH-V2FPS"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if ues.get_editor_world().get_name() != "L_AshTests_V2":
    raise RuntimeError(f"{TAG}: L_AshTests_V2 nicht offen")
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
# (Name, Ort m, Blick-Gier °, Wald ausblenden)
PUNKTE = [("Marktplatz Blick West", (0, 0), 180, False), ("Westrand am Wald", (-108, 0), 180, False),
          ("Westrand ohne Wald", (-108, 0), 180, True), ("Nordrand an der Kampfstrecke", (0, -152), -90, False),
          ("Marktplatz Blick Ost (Meer)", (0, 0), 0, False)]
st = {"t": 0.0, "i": -1, "dts": [], "erg": []}


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pawn():
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(welt(), PC) if p.is_locally_controlled()][0]


def wald(aus):
    for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), unreal.Actor):
        if a.get_name().startswith("BP_AshTree_") and abs(a.get_actor_location().x) > 12400 or (a.get_name().startswith("BP_AshTree_") and a.get_actor_location().y < -23000):
            a.set_actor_hidden_in_game(aus)


def stellen(i):
    name, (x, y), gier, ohne = PUNKTE[i]
    wald(ohne)
    p = pawn()
    p.set_actor_location(unreal.Vector(x * 100, y * 100, 300), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-3.0, yaw=gier))


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        try:
            if st["t"] > 8.0:
                k = int((st["t"] - 8.0) // 5.0)            # je Punkt 5 s: 2 s ankommen, 3 s messen
                if k != st["i"]:
                    if st["i"] >= 0 and st["dts"]:
                        d = sorted(st["dts"]); mittel = sum(d) / len(d)
                        st["erg"].append((PUNKTE[st["i"]][0], round(1 / mittel), round(1 / d[int(len(d) * 0.95) - 1])))
                        print(f"{TAG} {PUNKTE[st['i']][0]}: im Schnitt {1 / mittel:.0f} Bilder/s, langsamste 5 % {1 / d[int(len(d) * 0.95) - 1]:.0f}")
                    st["i"], st["dts"] = k, []
                    if k >= len(PUNKTE):
                        les.editor_request_end_play(); return
                    stellen(k)
                elif (st["t"] - 8.0) % 5.0 > 2.0:
                    st["dts"].append(unreal.GameplayStatics.get_world_delta_seconds(welt()))
        except Exception as e:
            print(f"{TAG} FEHLER {e}"); st["fehler"] = str(e); les.editor_request_end_play()
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        ok = len(st["erg"]) == len(PUNKTE) and "fehler" not in st
        print(f"{TAG} {'PASSED' if ok else 'FAILED'} {st['erg']}")


CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
