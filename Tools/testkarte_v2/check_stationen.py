# Testkarte V2: stationen.json (Orte aus S7evens Umbau, von stationen_anwenden gesetzt) gegen die Karte, höchstens 1 cm und 0,1 Grad Abweichung. Jedes Aufstell-Skript muss stationen_anwenden aufrufen, jedes seiner Teile muss in der Datei stehen. Ändert nichts.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/check_stationen.py   → Log ASH-STATIONEN PASSED / FAILED
import json, re, unreal

TAG = "ASH-STATIONEN"
T = "G:/Game/Tools/testkarte_v2/"
S = json.load(open(T + "stationen.json", encoding="utf-8"))
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = {}
for a in eas.get_all_level_actors():
    A.setdefault(a.get_actor_label(), a)
fehler, n, groesst = [], 0, 0.0
for ordner, teile in S.items():
    for label, (ort, rot) in teile.items():
        a = A.get(label)
        if not a or str(a.get_folder_path()) != f"V2/Neu/{ordner}":
            fehler.append(f"{label} fehlt in {ordner}"); continue
        p, r = a.get_actor_location(), a.get_actor_rotation()
        d = (p - unreal.Vector(*ort)).length()
        dr = max(abs((x - y + 180) % 360 - 180) for x, y in zip((r.roll, r.pitch, r.yaw), rot))
        groesst = max(groesst, d); n += 1
        if d > 1 or dr > 0.1:
            fehler.append(f"{label} {d:.1f} cm, {dr:.1f} Grad")
for skript, ordner in (("alchemytable", "Herstellen/Alchemie"), ("koehler", "Herstellen/Koehler"), ("steinmetz", "Herstellen/Steinmetz"), ("schneiderbank", "Kleidung/Schneiderbank"), ("gerbgestell", "Kleidung/Gerbgestell"), ("kleiderpuppe", "Kleidung/Puppe")):
    q = open(T + skript + ".py", encoding="utf-8").read()
    if "stationen_anwenden(ORDNER)" not in q:
        fehler.append(f"{skript}: ruft stationen_anwenden nicht auf")
    for label in re.findall(r'"(V2_[A-Za-z_]+)"', q):
        if not label.endswith("_") and label not in S[ordner]:
            fehler.append(f"{skript}: {label} nicht in der Datei")
    if skript == "kleiderpuppe":
        for k in ("V2_Puppe_Leer", "V2_Puppe_Wolle", "V2_Schild_Puppe_Leer", "V2_Schild_Puppe_Wolle"):
            if k not in S[ordner]:
                fehler.append(f"{skript}: {k} nicht in der Datei")
print(TAG, "PASSED" if not fehler else "FAILED", n, "Teile, größte Abweichung", round(groesst, 3), "cm", fehler[:12])
