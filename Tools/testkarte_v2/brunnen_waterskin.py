# Testkarte V2 (02.11., Regel „Testkarte mitziehen“): Trinkwasser in Stufe 1. Schild und Prüfpunkt am Brunnen im Hof Wasser; Fasern kommen vom Gras der Karte, die Werkbank von Hand.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Wasser/BrunnenWaterskin). Speichert nur die Karte.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/brunnen_waterskin.py   → Log ASH-NEU
import math
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Wasser/BrunnenWaterskin"
w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    b = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Test_Brunnen").get_actor_location()
    f = R["wasser"]; d = math.radians(f.get("dreh", 0))
    dx, dy = b.x / 100 - f["x"], b.y / 100 - f["y"]
    lx, ly = dx * math.cos(d) + dy * math.sin(d), -dx * math.sin(d) + dy * math.cos(d)
    schild("wasser", lx, ly, b.z + 380, "Waterskin: 8 Fiber, Workbench, Fill at Well", "V2_Schild_BrunnenWaterskin", ORDNER, 30)
    q = unreal.Vector(b.x + 200, b.y, b.z + 60)
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, q, unreal.Rotator(0, 0, 0)), "V2_wasser_BrunnenWaterskin_P", ORDNER)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Schild, Prüfpunkt am Brunnen; {len(alt)} alte Teile ersetzt; gespeichert={ok}")
