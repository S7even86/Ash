# ed43 (Aufgabe 4, nach ed40_plan_loeschen.py): Plan Charakter löschen über den ECHTEN Klickweg (Mausklick auf Delete und auf die Rückfrage), mit echten Daten aus ed40_daten (Kopie, S7evens Ordner bleibt unberührt).
# Aufruf: python ed40_plan_loeschen.py [an|aus]   (Schalter nur im Speicher)
import json, shutil, os, sys
QA = "H:/ASH/Saved/qa/hm"
sch = (sys.argv[1] if len(sys.argv) > 1 else "aus") == "an"
C = "/Game/Ash/UI/Menus/WBP_AshCharacters"
ID = "CHAR_641432EB49465AA06AF6A2B03F2AAA03_Host"
def klick(feld, seite=C): return {"op": "py", "code": "SEITE=%r; FELD=%r" % (seite, feld) + chr(10) + "exec(open('G:/Game/Tools/ed40_klickcode.py', encoding='utf-8').read())"}
S = [{"op": "wait", "s": 3}, {"op": "schalter", "v": sch}, {"op": "size", "v": "1920x1080"}, {"op": "wait", "s": 2},
     {"op": "wait", "s": 2}, {"op": "text", "cls": "/Game/Ash/UI/Menus/WBP_AshMainMenu", "felder": ["Spielername", "E0.ZusatzText"]}, {"op": "shot", "name": "ed43_4_vorher_menue"},
     {"op": "main", "fn": "CharactersAuf"}, {"op": "wait", "s": 3},
     {"op": "var", "cls": C, "name": "Recs"}, {"op": "dateien", "slots": [ID, ID + "_DELETED"]}, {"op": "optionen", "felder": ["AshCurrentCharacter"]},
     {"op": "shot", "name": "ed43_4_vorher"}, {"op": "wait", "s": 2},
     klick("KnopfLoeschen"), {"op": "wait", "s": 2}, {"op": "vis", "cls": C, "name": "Rueckfrage"}, {"op": "text", "cls": C, "felder": ["FrageText"]},
     {"op": "shot", "name": "ed43_4_frage"}, {"op": "wait", "s": 2},
     klick("FrageJa"), {"op": "wait", "s": 3},
     {"op": "var", "cls": C, "name": "Recs"}, {"op": "dateien", "slots": [ID, ID + "_DELETED"]}, {"op": "optionen", "felder": ["AshCurrentCharacter"]},
     {"op": "text", "cls": C, "felder": ["Leer", "DName"]}, {"op": "text", "cls": "/Game/Ash/UI/Menus/WBP_AshMainMenu", "felder": ["Spielername", "E0.ZusatzText"]},
     {"op": "shot", "name": "ed43_4_nachher"}, {"op": "wait", "s": 2},
     klick("KnopfZurueck"), {"op": "wait", "s": 2}, {"op": "klassen"},
     {"op": "text", "cls": "/Game/Ash/UI/Menus/WBP_AshMainMenu", "felder": ["Spielername", "E0.ZusatzText"]},
     {"op": "shot", "name": "ed43_4_zurueck"}, {"op": "wait", "s": 2},
     {"op": "schalter", "v": False}, {"op": "ende"}]
plan = {"bps": [], "schritte": S, "vorher": [{"art": "kopie", "von": f"{QA}/ed40_daten", "dateien": [ID + ".sav", "SAVE_LocalData.sav"] + [f for f in os.listdir(QA + "/ed40_daten") if f.startswith("SAVE_") and "LocalData" not in f and "Customization" not in f]}]}
json.dump(plan, open(f"{QA}/plan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("plan geschrieben, schalter", sch)
