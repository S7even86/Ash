"""Spielbilder der Wasser-Plugins (29.10.): Play auf L_AshTests_V2, die Figur wird nacheinander in Fluss, Meer und Badeteich
2 m unter die Oberfläche gehalten und aus der Spielerkamera fotografiert (HighResShot). Speichert nichts.
Bilder: Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png (neueste drei = Fluss, Meer, See).
Aufruf: ue_remote.py "G:/Game/Tools/wasser_plugins_spielbilder.py [Name:x:y:z …]"   → Log ASH-SPIELBILD (fertig mit „ENDE“)"""
import builtins
import math
import unreal

TAG = "ASH-SPIELBILD"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
fy = lambda x: 138 + 5 * math.sin(2 * math.pi * (x + 170) / 120)
ORTE = [("Fluss", (0.0, fy(0.0)), -200.0), ("Meer", (190.0, 0.0), -200.0), ("See", (-28.0, 82.0), -200.0)]
import sys
if len(sys.argv) > 1:                          # eigene Orte: Name:x:y:z (m), z. B. Meer_tief:190:0:-4
    ORTE = [(a.split(":")[0], (float(a.split(":")[1]), float(a.split(":")[2])), float(a.split(":")[3]) * 100) for a in sys.argv[1:]]
PLAN = []                                     # (Zeit s, Aufgabe)
for i, (name, (x, y), z) in enumerate(ORTE):
    PLAN += [(10 + i * 7, ("hin", x, y, z)), (15 + i * 7, ("bild", name))]
PLAN.append((10 + len(ORTE) * 7, ("ende",)))
st = {"t": 0.0, "i": 0, "halt": None}


def host():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)
    w = sorted(w, key=lambda x: unreal.GameplayStatics.get_game_mode(x) is None)[0]
    return w, unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()


def takt(dt):
    st["t"] += dt
    if not les.is_in_play_in_editor():
        if st["i"] >= len(PLAN):
            unreal.unregister_slate_post_tick_callback(builtins._ash_spielbild)
            unreal.log(f"{TAG} ENDE")
        return
    if st["halt"]:
        try:
            host()[1].set_actor_location(st["halt"], False, True)
        except Exception:
            pass
    if st["i"] >= len(PLAN) or st["t"] < PLAN[st["i"]][0]:
        return
    job = PLAN[st["i"]][1]
    st["i"] += 1
    if job[0] == "hin":
        st["halt"] = unreal.Vector(job[1] * 100, job[2] * 100, job[3])
    elif job[0] == "bild":
        w, ch = host()
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720")
        unreal.log(f"{TAG} Bild {job[1]}")
    else:
        st["halt"] = None
        les.editor_request_end_play()


alt = getattr(builtins, "_ash_spielbild", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
les.editor_request_begin_play()
builtins._ash_spielbild = unreal.register_slate_post_tick_callback(takt)
